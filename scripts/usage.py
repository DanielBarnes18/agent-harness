"""Count skill use in Claude Code and Codex session logs. Antigravity is not counted."""

import collections
import pathlib
import re
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = sorted(p.name for p in (ROOT / "skills").iterdir())
DAYS = 60
PATTERNS = {
    ".claude/projects": [r'"name":"Skill","input":\{"skill":"([\w-]+)"', r"<command-name>/([\w-]+)</command-name>"],
    ".codex/sessions": [r"skills[\\/]+([\w-]+)[\\/]+SKILL\.md"],
}


def main() -> None:
    since = time.time() - DAYS * 86400
    sessions = collections.Counter()
    for folder, patterns in PATTERNS.items():
        base = pathlib.Path.home() / folder
        for log in base.rglob("*.jsonl"):
            if log.stat().st_mtime < since:
                continue
            text = log.read_text(encoding="utf-8", errors="ignore")
            used = {name for pattern in patterns for name in re.findall(pattern, text)}
            sessions.update(used & set(NAMES))
    print(f"Sessions that used each skill, last {DAYS} days")
    for name in sorted(NAMES, key=lambda n: -sessions[n]):
        print(f"{sessions[name]:4}  {name}")


if __name__ == "__main__":
    main()
