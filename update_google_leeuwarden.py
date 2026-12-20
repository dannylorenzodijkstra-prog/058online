import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

GOOGLE_RSS = (
    "https://news.google.com/rss/search?"
    + urllib.parse.urlencode({
        "q": '"Leeuwarden"',
        "hl": "nl",
        "gl": "NL",
        "ceid": "NL:nl",
    })
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def fetch_xml(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def resolve_real_url(url: str) -> str:
    """Volgt redirects van Google Nieuws naar de echte artikel-URL."""
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers=HEADERS, method="GET")
        with urllib.request.urlopen(req, timeout=10) as resp:
            final_url = resp.geturl()
            if final_url and "news.google.com" not in final_url:
                return final_url
    except Exception:
        pass
    return url


def clean_text(raw: str) -> str:
    return re.sub(r"\s+", " ", (raw or "")).strip()


def load_leeuwarden_news(limit: int = 12) -> list[dict]:
    xml_text = fetch_xml(GOOGLE_RSS)
    root = ET.fromstring(xml_text)
    items = []

    for item in root.findall("./channel/item"):
        raw_title = clean_text(item.findtext("title"))
        raw_link = clean_text(item.findtext("link"))
        pub_date = clean_text(item.findtext("pubDate"))
        description = clean_text(item.findtext("description"))

        source_el = item.find("source")
        source_name = clean_text(source_el.text) if source_el is not None else "Google Nieuws"

        # Strikt filter: alleen items waar Leeuwarden echt in voorkomt
        if "leeuwarden" not in raw_title.lower() and "leeuwarden" not in description.lower():
            continue

        short_title = raw_title.rsplit(" - ", 1)[0].strip() if " - " in raw_title else raw_title
        real_link = resolve_real_url(raw_link)

        items.append({
            "type": "leeuwarden",
            "label": source_name,
            "title": short_title,
            "link": real_link,
            "pubDate": pub_date,
        })

        if len(items) >= limit:
            break

    return items


def main() -> None:
    items = load_leeuwarden_news(limit=12)
    payload = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
    with open("google-leeuwarden.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
