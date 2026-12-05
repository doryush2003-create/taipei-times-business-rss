#!/usr/bin/env python3
"""Build an RSS 2.0 feed from the Taipei Times Business section."""
from __future__ import annotations

import email.utils
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

SOURCE_URL = "https://www.taipeitimes.com/News/biz"
SITE_ROOT = "https://www.taipeitimes.com"
OUTPUT_FILE = "feed.xml"
MAX_ITEMS = 60

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; TaipeiTimesBusinessRSS/1.0; +https://github.com/)"
}
DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def parse_date(text: str):
    match = DATE_RE.search(text or "")
    if not match:
        return None
    try:
        return datetime.strptime(match.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def extract_articles(html: str):
    soup = BeautifulSoup(html, "html.parser")
    found = {}
    for anchor in soup.find_all("a", href=True):
        href = urljoin(SITE_ROOT, anchor["href"])
        path = urlparse(href).path
        if not re.search(r"^/News/biz/archives/\d{4}/\d{2}/\d{2}/\d+$", path):
            continue

        title = clean_text(anchor.get_text(" ", strip=True))
        if len(title) < 8:
            continue

        # Use the nearest compact container to collect the date and a short summary.
        container = anchor
        for _ in range(5):
            if container.parent is None:
                break
            container = container.parent
            text = clean_text(container.get_text(" ", strip=True))
            if len(text) > len(title) + 20:
                break

        container_text = clean_text(container.get_text(" ", strip=True))
        published = parse_date(container_text)
        summary = container_text.replace(title, "", 1).strip(" -|")
        if len(summary) > 700:
            summary = summary[:697].rsplit(" ", 1)[0] + "..."

        found[href] = {
            "title": title,
            "link": href,
            "summary": summary or "Taipei Times Business article.",
            "published": published,
        }

    articles = list(found.values())
    # Newest first when dates are available; retain page order for undated items.
    articles.sort(
        key=lambda item: item["published"] or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return articles[:MAX_ITEMS]


def build_rss(items):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "Taipei Times - Business"
    ET.SubElement(channel, "link").text = SOURCE_URL
    ET.SubElement(channel, "description").text = (
        "Latest articles from the Business section of Taipei Times."
    )
    ET.SubElement(channel, "language").text = "en"
    ET.SubElement(channel, "lastBuildDate").text = email.utils.format_datetime(
        datetime.now(timezone.utc)
    )

    for article in items:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = article["title"]
        ET.SubElement(item, "link").text = article["link"]
        ET.SubElement(item, "guid", isPermaLink="true").text = article["link"]
        ET.SubElement(item, "description").text = article["summary"]
        if article["published"]:
            ET.SubElement(item, "pubDate").text = email.utils.format_datetime(
                article["published"]
            )

    ET.indent(rss, space="  ")
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True)


def main():
    response = requests.get(SOURCE_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()
    articles = extract_articles(response.text)
    if not articles:
        raise RuntimeError(
            "No Business article links were found. The site may have changed its HTML "
            "or blocked the request; feed.xml was not overwritten."
        )
    with open(OUTPUT_FILE, "wb") as output:
        output.write(build_rss(articles))
    print(f"Generated {OUTPUT_FILE} with {len(articles)} articles.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"RSS generation failed: {exc}", file=sys.stderr)
        raise
