"""The sources of the radio and the television (ovos.radio.provider and
ovos.tv.provider) are plugins, not tools."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import generate_klondike_data as g  # noqa: E402


def kind(group):
    pyproject = f'[project.entry-points."{group}"]\ndr = "x:Provider"\n'
    return g.derive_component_type(g.derive_entry_point_groups("", pyproject))


def test_radio_and_tv_sources():
    assert kind("ovos.radio.provider") == "Radio Source Plugin"
    assert kind("ovos.tv.provider") == "TV Source Plugin"
    assert g.type_group("TV Source Plugin") == "Plugin"


def test_media_providers_are_as_before():
    assert kind("opm.media.provider") == "Provider Plugin"


if __name__ == "__main__":
    test_radio_and_tv_sources()
    test_media_providers_are_as_before()
    print("ok")
