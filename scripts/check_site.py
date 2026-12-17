"""Check generated HTML metadata, local links/fragments, and private markers."""
from __future__ import annotations

import argparse
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

from check_content import UNSAFE


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.meta = {}
        self.canonical = ""
        self.title = ""
        self.in_title = False
        self.h1 = 0
        self.main = 0
        self.problems = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "main":
            self.main += 1
        if tag == "meta":
            self.meta[attrs.get("name", attrs.get("property", ""))] = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href", "")
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append(attrs[attr])
        if tag == "img" and "alt" not in attrs:
            self.problems.append("image missing alt")
        if tag == "iframe" and not attrs.get("title"):
            self.problems.append("iframe missing title")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def check(destination: Path, base_url: str) -> list[str]:
    pages = {}
    issues = []
    base = urlparse(base_url)
    for path in sorted(destination.rglob("*.html")):
        page = Page()
        page.feed(path.read_text())
        pages[path.resolve()] = page
        label = path.relative_to(destination)
        for key in ("description", "viewport", "og:title", "og:description", "og:url", "twitter:title", "twitter:description"):
            if not page.meta.get(key):
                issues.append(f"{label}: missing {key}")
        if not page.title or page.h1 != 1 or page.main != 1:
            issues.append(f"{label}: expected title, one h1, and one main")
        if not page.canonical.startswith(base_url):
            issues.append(f"{label}: incorrect canonical URL")
        issues.extend(f"{label}: {p}" for p in page.problems)
    if not pages:
        issues.append("No generated HTML found")
    for path, page in pages.items():
        relative = path.relative_to(destination.resolve()).as_posix()
        current = urljoin(base_url, relative)
        for link in page.links:
            url = urlparse(urljoin(current, link))
            if url.scheme not in {"http", "https"} or url.netloc != base.netloc:
                continue
            link_path = unquote(url.path)
            prefix = base.path.rstrip("/")
            if prefix and not (link_path == prefix or link_path.startswith(prefix + "/")):
                issues.append(f"{relative}: link escapes deployment base: {link}")
                continue
            target = destination / link_path[len(prefix):].lstrip("/")
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                issues.append(f"{relative}: broken local link: {link}")
            elif url.fragment and target.resolve() in pages and unquote(url.fragment) not in pages[target.resolve()].ids:
                issues.append(f"{relative}: broken fragment: {link}")
    for path in destination.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".xml", ".json", ".txt", ".md"}:
            if UNSAFE.search(path.read_text()):
                issues.append(f"{path.relative_to(destination)}: private content marker or URL in build")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    parser.add_argument("--base-url", default="https://www.jayden-hansen.com/")
    args = parser.parse_args()
    problems = check(args.destination.resolve(), args.base_url)
    for problem in problems:
        print("ERROR:", problem, file=sys.stderr)
    if problems:
        sys.exit(1)
    print("Generated-site checks passed: metadata, landmarks, local links, fragments, and private markers.")
