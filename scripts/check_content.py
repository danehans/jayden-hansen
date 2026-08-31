"""Fail-closed checks for PUBLIC source. A draft in this repo is still public."""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Owner confirmed this exact athlete URL works signed out. Other clientrms
# routes, IDs, query strings, and suffixes still require explicit review.
UNSAFE = re.compile(r"""CONFIDENTIAL_TESORO_REPORT|PRIVATE_REPORT_DO_NOT_PUBLISH|app\.hudl\.com/watch|recruit-match\.ncsasports\.org/clientrms(?!/athlete_profiles/16160133(?=["'<>\s)]|$))|file://|/Users/|/home/[^ /]+/|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}""", re.I)
MEDIA = {".mp4", ".mov", ".webm", ".mkv", ".avi"}


def read_markdown(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("+++\n"):
        raise ValueError("use TOML front matter enclosed by +++")
    front, sep, body = text[4:].partition("\n+++\n")
    if not sep:
        raise ValueError("front matter closing delimiter missing")
    return tomllib.loads(front), body


def errors(root: Path = ROOT) -> list[str]:
    found = []
    site = root / "site"
    if (root / "reports").exists():
        found.append("reports/: private reports belong in the PRIVATE reports repository")
    config = tomllib.loads((site / "hugo.toml").read_text())
    # Prevent public input roots from being redirected into sibling private files.
    for key in ("module", "contentDir", "dataDir", "staticDir", "assetDir", "theme", "themesDir"):
        if key in config:
            found.append(f"hugo.toml: {key} requires a reviewed policy change")
    if config.get("buildDrafts") or config.get("buildFuture") or config.get("buildExpired"):
        found.append("hugo.toml: drafts/future/expired content must not be enabled")
    if config.get("markup", {}).get("goldmark", {}).get("renderer", {}).get("unsafe"):
        found.append("hugo.toml: raw HTML must remain disabled; use reviewed shortcodes")
    for name in ("content", "data", "static", "assets"):
        base = site / name
        if base.is_symlink():
            found.append(f"{base.relative_to(root)}: symlink prohibited")
            continue
        for path in sorted(base.rglob("*")):
            label = str(path.relative_to(root))
            if path.is_symlink():
                found.append(f"{label}: symlink prohibited")
                continue
            if not path.is_file():
                continue
            if path.suffix.lower() in MEDIA:
                found.append(f"{label}: host video externally, not in this repository")
            if path.stat().st_size > 8 * 1024 * 1024:
                found.append(f"{label}: asset exceeds 8 MiB; optimize or host externally")
            if path.suffix.lower() in {".md", ".html", ".json", ".toml", ".yaml", ".yml", ".txt", ".csv", ".svg"}:
                text = path.read_text(encoding="utf-8")
                if UNSAFE.search(text):
                    found.append(f"{label}: private marker, authenticated film URL, local path, or credential pattern")
            if name != "content" or path.suffix != ".md":
                continue
            try:
                front, body = read_markdown(path)
                params = front.get("params", {})
                if params.get("audience") != "public":
                    raise ValueError("audience must be public, EVEN FOR DRAFTS")
                if not front.get("title") or not front.get("description"):
                    raise ValueError("title and description required")
                if "draft" in front and not isinstance(front["draft"], bool):
                    raise ValueError("draft must be a boolean")
                if not front.get("draft", False):
                    if params.get("approved") is not True or not str(params.get("reviewed_by", "")).strip():
                        raise ValueError("published content needs approved=true and reviewed_by")
                    if "TODO" in body or "REPLACE_ME" in body:
                        raise ValueError("unresolved placeholder in published body")
                if path.parent != site / "content" and path.parts[-3] in {"reports", "film"} and path.name == "index.md":
                    for key in ("season", "category", "review_scope"):
                        if not params.get(key):
                            raise ValueError(f"entry needs params.{key}")
                    if not front.get("date"):
                        raise ValueError("entry needs date")
                if "{{< youtube" in body:
                    for shortcode in re.findall(r"\{\{< youtube\s+(.*?)\s*>\}\}", body):
                        if not re.search(r'id="[A-Za-z0-9_-]{11}"', shortcode) or not re.search(r'title="[^"\n]+"', shortcode):
                            raise ValueError("YouTube shortcode needs an 11-character ID and title")
            except (ValueError, tomllib.TOMLDecodeError) as exc:
                found.append(f"{label}: {exc}")
    return found


if __name__ == "__main__":
    problems = errors()
    for problem in problems:
        print("ERROR:", problem, file=sys.stderr)
    if problems:
        sys.exit(1)
    print("Public-source checks passed. Human review is still required for facts, privacy, and media rights.")
