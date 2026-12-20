"""Build a local, attributed Amharic Wikipedia document pool for review."""

import argparse
import json
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API = "https://am.wikipedia.org/w/api.php"
LICENSE = "CC-BY-SA-4.0"


class ParagraphParser(HTMLParser):
    """Extract article paragraphs and omit inline reference markers."""

    def __init__(self):
        super().__init__()
        self.paragraphs: list[str] = []
        self.current: list[str] | None = None
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.current = []
        if tag in {"sup", "script", "style"}:
            self.ignored += 1

    def handle_endtag(self, tag):
        if tag in {"sup", "script", "style"} and self.ignored:
            self.ignored -= 1
        if tag == "p" and self.current is not None:
            paragraph = " ".join("".join(self.current).split())
            if any("\u1200" <= char <= "\u137f" for char in paragraph):
                self.paragraphs.append(paragraph)
            self.current = None

    def handle_data(self, data):
        if self.current is not None and not self.ignored:
            self.current.append(data)


def fetch_page(title: str | None = None, *, revision: int | None = None, paragraph_limit: int = 3, use_curl: bool = False) -> dict:
    if not 1 <= paragraph_limit <= 10:
        raise ValueError("Paragraph limit must be from 1 to 10")
    if (title is None) == (revision is None):
        raise ValueError("Provide either a title or an exact revision ID")
    params = {"action": "parse", "prop": "text|revid", "format": "json", "formatversion": 2}
    if revision is not None:
        if revision <= 0:
            raise ValueError("Revision ID must be positive")
        params["oldid"] = revision
    else:
        params.update(page=title, redirects=1)
    url = API + "?" + urlencode(params)
    user_agent = "FidelSearchResearch/0.1 (https://github.com/Nahom-Ta/fidel-search)"
    if use_curl:
        response = subprocess.run(["curl", "--fail", "--silent", "--show-error", "--max-time", "30", "--user-agent", user_agent, url], check=True, capture_output=True)
        payload = json.loads(response.stdout)
    else:
        request = Request(url, headers={"User-Agent": user_agent})
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    if "error" in payload:
        raise ValueError(f"Wikipedia API error for {title or revision}: {payload['error']}")
    page = payload["parse"]
    if revision is not None and page["revid"] != revision:
        raise ValueError(f"Requested revision {revision}, received {page['revid']}")
    parser = ParagraphParser()
    parser.feed(page["text"])
    parser.close()
    paragraphs = parser.paragraphs[:paragraph_limit]
    if not paragraphs:
        raise ValueError(f"No Ethiopic-language article paragraphs for {title or revision}")
    revision = page["revid"]
    return {
        "id": f"amwiki-{page['pageid']}-{revision}",
        "text": "\n\n".join(paragraphs),
        "title": page["title"],
        "source_url": f"https://am.wikipedia.org/w/index.php?oldid={revision}",
        "revision": revision,
        "license": LICENSE,
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "attribution": "Amharic Wikipedia contributors (see source revision and page history)",
        "modifications": "Selected paragraphs, converted HTML to plain text, omitted reference markers, collapsed whitespace.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("titles", nargs="*", help="Amharic Wikipedia article titles")
    parser.add_argument("--revision", type=int, action="append", default=[], help="Fetch a pinned revision; repeat for multiple revisions")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--paragraphs", type=int, default=3)
    parser.add_argument("--curl", action="store_true", help="Use the system curl client with normal TLS verification")
    args = parser.parse_args()
    if bool(args.titles) == bool(args.revision):
        parser.error("Provide article titles or --revision IDs")
    documents = {}
    for title in args.titles:
        document = fetch_page(title, paragraph_limit=args.paragraphs, use_curl=args.curl)
        documents[document["id"]] = document
    for revision in args.revision:
        document = fetch_page(revision=revision, paragraph_limit=args.paragraphs, use_curl=args.curl)
        documents[document["id"]] = document
    fixture = {"documents": list(documents.values()), "queries": [], "corpus_license": LICENSE, "review_status": "pending"}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(fixture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
