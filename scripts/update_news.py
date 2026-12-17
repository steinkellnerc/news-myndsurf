#!/usr/bin/env python3
"""Build the static F1 edition from BBC Sport's public Formula 1 RSS feed."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

FEED_URL = "https://feeds.bbci.co.uk/sport/formula1/rss.xml"
OUT = Path(__file__).resolve().parents[1] / "data" / "news.json"


def plain(text):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()


def main():
    request = urllib.request.Request(FEED_URL, headers={"User-Agent": "PaddockWire/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())
    items = root.findall("./channel/item")
    stories = []
    for item in items[:20]:
        title = escape(plain(item.findtext("title")))
        summary = escape(plain(item.findtext("description"))) or title
        link = plain(item.findtext("link"))
        if not title or not link:
            continue
        stories.append({
            "id": len(stories) + 1,
            "rank": f"{len(stories) + 1:02d}",
            "isLead": len(stories) == 0,
            "isBreaking": False,
            "category": "Driver News" if re.search(r"Verstappen|Hamilton|Norris|Leclerc|Russell|Piastri|Alonso|Sainz|Antonelli", title, re.I) else "Team Moves",
            "teamAccent": "#E10600",
            "teamLabel": "Formula 1",
            "timeAgo": plain(item.findtext("pubDate")) or "Today",
            "readTime": "2 min read",
            "title": title,
            "summary": summary,
            "chips": ["F1", "BBC Sport"],
            "bullets": [summary],
            "url": link if link.startswith("https://www.bbc.com/") or link.startswith("https://www.bbc.co.uk/") else "",
        })
    if not stories:
        raise RuntimeError("The RSS feed contained no usable stories; leaving the previous edition intact.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated_at": datetime.now(timezone.utc).isoformat(), "source": FEED_URL, "stories": stories}, ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {len(stories)} stories to {OUT}")


if __name__ == "__main__":
    main()
