"""Create a PUBLIC-SAFE draft. Never copy confidential reports into this repo."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def create(kind: str, date: str, title: str, season: int, opponent: str) -> Path:
    dt.date.fromisoformat(date)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("title needs at least one letter or digit")
    directory = ROOT / "site/content" / ("reports" if kind == "report" else "film") / f"{date}-{slug}"
    if directory.exists():
        raise FileExistsError(f"Refusing to overwrite {directory}")
    text = (ROOT / "templates" / f"{kind}.md").read_text()
    replacements = {"TITLE": json.dumps(title), "DATE": json.dumps(date), "SEASON": str(season), "OPPONENT": json.dumps(opponent)}
    for key, value in replacements.items():
        text = text.replace("@@" + key + "@@", value)
    directory.mkdir(parents=True)
    path = directory / "index.md"
    path.write_text(text)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["report", "film"])
    parser.add_argument("--date", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--season", type=int, required=True)
    parser.add_argument("--opponent", default="")
    args = parser.parse_args()
    path = create(args.kind, args.date, args.title, args.season, args.opponent)
    print(path.relative_to(ROOT))
    print("Draft created. This repository and its history are PUBLIC. Add only public-safe material.")
