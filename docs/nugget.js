// The newest story from OVOS Klondike Nugget (emkay.ai/nugget), read from its feed on the
// same site. Without the feed the line stays hidden.
(async () => {
  try {
    const answer = await fetch("/nugget/feed.xml");
    if (!answer.ok) return;
    const item = new DOMParser().parseFromString(await answer.text(), "text/xml").querySelector("item");
    const title = item.querySelector("title").textContent;
    const link = item.querySelector("link").textContent.trim();
    if (!title || !link.startsWith("https://emkay.ai/nugget/")) return;
    const a = document.createElement("a");
    a.href = link;
    a.textContent = title;
    const line = document.getElementById("nugget-line");
    line.append("Fresh from the press: ", a);
    line.hidden = false;
  } catch { /* no paper today */ }
})();
