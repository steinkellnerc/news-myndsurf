#!/usr/bin/env python3
"""Build the static Myndsurf News edition from several public RSS/Atom feeds."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlparse

BBC = ("bbc.co.uk", "bbc.com")
GUARDIAN = ("theguardian.com",)

# (category, feed URL, domains allowed for story links)
FEEDS = [
    ("Business", "https://feeds.bbci.co.uk/news/business/rss.xml", BBC),
    ("Business", "https://www.theguardian.com/uk/business/rss", GUARDIAN),
    ("Business", "https://www.cnbc.com/id/10001147/device/rss/rss.html", ("cnbc.com",)),
    ("Tech", "https://feeds.bbci.co.uk/news/technology/rss.xml", BBC),
    ("Tech", "https://www.theguardian.com/uk/technology/rss", GUARDIAN),
    ("Tech", "https://feeds.arstechnica.com/arstechnica/index", ("arstechnica.com",)),
    ("Tech", "https://techcrunch.com/feed/", ("techcrunch.com",)),
    ("Motorsport", "https://feeds.bbci.co.uk/sport/formula1/rss.xml", BBC),
    ("Motorsport", "https://www.theguardian.com/sport/formulaone/rss", GUARDIAN),
    ("Motorsport", "https://www.autosport.com/rss/f1/news/", ("autosport.com",)),
    ("Motorsport", "https://www.motorsport.com/rss/all/news/", ("motorsport.com",)),
    ("Sport", "https://feeds.bbci.co.uk/sport/rss.xml", BBC),
    ("Sport", "https://www.theguardian.com/uk/sport/rss", GUARDIAN),
]
PER_FEED = 15
PER_CATEGORY = 8
SUMMARY_CHARS = 280
OUT = Path(__file__).resolve().parents[1] / "data" / "news.json"
EPOCH = datetime.min.replace(tzinfo=timezone.utc)


def plain(text):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()


def clip(text, limit=SUMMARY_CHARS):
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:. ") + "\u2026"


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def child_text(el, *names):
    for name in names:
        for c in el:
            if local(c.tag) == name:
                text = "".join(c.itertext())
                if text.strip():
                    return text
    return ""


def child_link(el):
    for c in el:
        if local(c.tag) != "link":
            continue
        href = c.get("href")
        if href and c.get("rel", "alternate") == "alternate":
            return href.strip()
        if c.text and c.text.strip():
            return c.text.strip()
    return ""


def parse_date(text):
    text = (text or "").strip()
    if not text:
        return None
    try:
        dt = parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def host_ok(link, domains):
    parsed = urlparse(link)
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and any(host == d or host.endswith("." + d) for d in domains)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "MyndsurfNews/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return ET.fromstring(response.read())


def read_feed(category, url, domains):
    root = fetch(url)
    entries = [e for e in root.iter() if local(e.tag) in ("item", "entry")]
    found = []
    for entry in entries[:PER_FEED]:
        title = plain(child_text(entry, "title"))
        link = child_link(entry)
        if not title or not link or not host_ok(link, domains):
            continue
        summary = clip(plain(child_text(entry, "description", "summary", "content"))) or title
        found.append({
            "category": category,
            "date": parse_date(child_text(entry, "pubDate", "published", "updated", "date")),
            "title": title,
            "summary": summary,
            "url": link,
        })
    return found


def main():
    collected = []
    for category, url, domains in FEEDS:
        try:
            items = read_feed(category, url, domains)
            print(f"{category}: {len(items)} stories from {url}")
            collected.extend(items)
        except Exception as exc:  # one broken feed must not stop the edition
            print(f"Warning: skipped {url}: {exc}")

    collected.sort(key=lambda s: s["date"] or EPOCH, reverse=True)
    seen, per_category, picked = set(), {}, []
    for item in collected:
        key = re.sub(r"\W+", " ", item["title"].lower()).strip()
        if key in seen or per_category.get(item["category"], 0) >= PER_CATEGORY:
            continue
        seen.add(key)
        per_category[item["category"]] = per_category.get(item["category"], 0) + 1
        picked.append(item)

    if not picked:
        raise RuntimeError("No feed returned usable stories; leaving the previous edition intact.")

    stories = []
    for i, item in enumerate(picked):
        stories.append({
            "id": i + 1,
            "rank": f"{i + 1:02d}",
            "isLead": i == 0,
            "category": item["category"],
            "timeAgo": item["date"].isoformat() if item["date"] else "Today",
            "title": escape(item["title"]),
            "summary": escape(item["summary"]),
            "bullets": [],
            "url": item["url"],
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated_at": datetime.now(timezone.utc).isoformat(), "stories": stories}, ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {len(stories)} stories to {OUT} ({per_category})")


if __name__ == "__main__":
    main()
