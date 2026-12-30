#!/usr/bin/env python3
"""Finding every repo there is, without the network:

1. a search with more results than GitHub hands out is split until all are found
2. an answer with only part of the results stops the run instead of dropping repos
3. an organisation's list is read to the end, without archived repos
4. which forks count
5. HiveMind's plugins and the groups from before OVOS had its own are plugins
6. which packaging files use OVOS
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate_klondike_data as g  # noqa: E402

g.SEARCH_PAUSE = 0


class GitHub:
    """Answers searches like GitHub: at most 1000 results of one search."""

    def __init__(self, repos, incomplete=0):
        self.repos, self.incomplete = repos, incomplete

    def __call__(self, _api, url):
        page = int(re.search(r"&page=(\d+)", url).group(1))
        since, until = re.search(r"created:([\d-]+)\.\.([\d-]+)", url).groups()
        hits = [r for r in self.repos if since <= r["created"] <= until]
        partial = self.incomplete > 0
        self.incomplete -= 1
        shown = hits[:g.SEARCH_CAP][(page - 1) * 100:page * 100]
        return {"total_count": len(hits), "incomplete_results": partial, "items": shown}


def repos(n):
    return [{"full_name": f"o/ovos-{i}", "pushed_at": "2026-12-30T00:00:00Z",
             "created": str(date(2020, 1, 1) + timedelta(days=i % 2000))} for i in range(n)]


def test_past_the_cap():
    g.gh_json = GitHub(repos(2506))
    assert len(g.search_repos("ovos+in:name")) == 2506
    g.gh_json = GitHub(repos(1000))
    assert len(g.search_repos("ovos+in:name")) == 1000
    g.gh_json = GitHub([])
    assert g.search_repos("ovos+in:name") == set()


def test_partial_answers():
    g.gh_json = GitHub(repos(50), incomplete=2)
    assert len(g.search_repos("topic:ovos")) == 50
    g.gh_json = GitHub(repos(50), incomplete=99)
    try:
        g.search_repos("topic:ovos")
    except RuntimeError:
        return
    raise AssertionError("a run on partial results must stop")


def test_org_list():
    items = [{"full_name": f"JarbasHiveMind/r{i}", "archived": i % 10 == 0} for i in range(130)]
    g.gh_json = lambda _api, url: items[:100] if url.endswith("&page=1") else items[100:]
    found = g.list_org_repos("JarbasHiveMind")
    assert len(found) == 117 and "JarbasHiveMind/r10" not in found


def fork(name, parent, parent_archived=False):
    return {"full_name": name, "fork": True, "parent": {"full_name": parent, "archived": parent_archived}}


def test_forks():
    assert not g.is_working_copy({"full_name": "anyone/ovos-skill-x", "fork": False})
    assert g.is_working_copy(fork("someone/ovos-core", "OpenVoiceOS/ovos-core"))
    assert g.is_working_copy(fork("OscillateLabsLLC/ovos-workshop", "OpenVoiceOS/ovos-workshop"))
    assert not g.is_working_copy(fork("OscillateLabsLLC/ovos-skill-openhab", "openhab/openhab-mycroft"))
    assert not g.is_working_copy(fork("OpenVoiceOS/ovos-core", "MycroftAI/mycroft-core"))
    assert not g.is_working_copy(fork("OpenVoiceOS/ovos-skill-alerts", "NeonGeckoCom/skill-alerts"))
    assert not g.is_working_copy(fork("NeonGeckoCom/neon_enclosure", "OpenVoiceOS/ZZZ-ovos_enclosure", True))


def kind(*groups):
    pyproject = "".join(f'[project.entry-points."{group}"]\nx = "x:X"\n' for group in groups)
    return g.derive_component_type(g.derive_entry_point_groups("", pyproject))


def test_plugin_kinds():
    assert kind("hivemind.database") == "HiveMind Plugin"
    assert kind("hivemind.agent.protocol") == "HiveMind Plugin"
    assert kind("mycroft.plugin.stt", "mycroft.plugin.stt.config") == "STT Plugin"
    assert kind("neon.plugin.text") == "Transformer Plugin"
    assert kind("neon.plugin.solver") == "Solver Plugin"
    assert kind("opm.media.audio", "mycroft.plugin.audioservice") == "Audio Plugin"
    assert kind("opm.phal", "mycroft.plugin.audioservice") == "PHAL Plugin"   # OVOS' own group decides
    assert kind("opm.transformer.tts") == "Transformer Plugin"
    assert kind("opm.VAD") == "VAD Plugin"
    assert kind("hivemind.service") is None
    assert g.type_group("HiveMind Plugin") == "Plugin"


def test_uses_ovos():
    assert g.uses_ovos('dependencies = ["ovos-bus-client>=1.0"]')
    assert g.uses_ovos('name = "hivemind-usenet"')
    assert g.uses_ovos("", None, "numpy\novos_utils\n")
    assert not g.uses_ovos('name = "z85base91"\nurl = "https://github.com/JarbasHiveMind/hivemind-core"')
    assert not g.uses_ovos('name = "usenet"\ndescription = "NNTP client"')


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name)
