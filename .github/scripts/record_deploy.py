"""Adds the deploy that just finished to the Deployments table in README.md (newest first).

Usage: record_deploy.py <tag> <sha> <subject> [repo]   (run by .github/workflows/deploy.yml)
The table sits between the deployments:start and deployments:end markers; the newest KEEP rows stay.
"""
import datetime
import re
import sys
from pathlib import Path

KEEP = 15
START, END = "<!-- deployments:start -->", "<!-- deployments:end -->"
HEADER = "| Deployed (UTC) | Release tag | Commit | Change |\n| --- | --- | --- | --- |"


def main(tag: str, sha: str, subject: str, repo: str = "chilj/jawaharchiluveru.pro", readme: str = "README.md") -> bool:
    path = Path(readme)
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit("README.md has no deployments markers")
    head, rest = text.split(START, 1)
    block, tail = rest.split(END, 1)
    rows = [line for line in block.splitlines() if line.startswith("| ") and not line.startswith(("| Deployed", "| ---"))]
    if any(f"`{tag}`" in r for r in rows):
        return False  # already recorded (a re-run)
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    change = re.sub(r"\s+", " ", subject).replace("|", "\\|").strip()[:120]
    row = f"| {when} | `{tag}` | [`{sha[:7]}`](https://github.com/{repo}/commit/{sha}) | {change} |"
    rows = [row, *rows][:KEEP]
    path.write_text(f"{head}{START}\n{HEADER}\n" + "\n".join(rows) + f"\n{END}{tail}", encoding="utf-8")
    return True


if __name__ == "__main__":
    changed = main(*sys.argv[1:])
    print("README updated" if changed else "Already recorded")
