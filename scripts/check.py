"""Check the harness. Exit code 1 on any problem."""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAX_BODY_LINES = 120
MAX_GLOBAL_LINES = 70
MAX_AUTO_DESCRIPTION_CHARS = 4000
USER_PREFIX = "Only when the user names this skill."


def main() -> int:
    errors = []
    auto_chars = auto = user = 0
    for folder in sorted((ROOT / "skills").iterdir()):
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"---\n(.*?)\n---\n(.*)", text.replace("\r", ""), re.DOTALL)
        if not match:
            errors.append(f"{folder.name}: no frontmatter")
            continue
        meta = dict(line.split(": ", 1) for line in match[1].splitlines() if ": " in line)
        description = meta.get("description", "")
        manual = meta.get("disable-model-invocation") == "true"
        if meta.get("name") != folder.name:
            errors.append(f"{folder.name}: name does not match the folder")
        if not 0 < len(description) <= 1024:
            errors.append(f"{folder.name}: description missing or too long")
        if ": " in description:
            errors.append(f"{folder.name}: ': ' in an unquoted description breaks YAML")
        if manual != description.startswith(USER_PREFIX):
            errors.append(f"{folder.name}: flag and description prefix disagree")
        if manual != (folder / "agents" / "openai.yaml").exists():
            errors.append(f"{folder.name}: run scripts/sync.ps1 to update the Codex policy")
        if len(match[2].splitlines()) > MAX_BODY_LINES:
            errors.append(f"{folder.name}: body too long, move detail to references/")
        if manual:
            user += 1
        else:
            auto += 1
            auto_chars += len(description)

    for doc in ROOT.glob("skills/**/*.md"):
        for target in re.findall(r"\]\((?!https?:)([^)#]+)", doc.read_text(encoding="utf-8")):
            if not (doc.parent / target).exists():
                errors.append(f"{doc.relative_to(ROOT)}: broken link {target}")

    if len((ROOT / "global" / "AGENTS.md").read_text(encoding="utf-8").splitlines()) > MAX_GLOBAL_LINES:
        errors.append("global/AGENTS.md is too long")
    if auto_chars > MAX_AUTO_DESCRIPTION_CHARS:
        errors.append(f"model-invoked descriptions use {auto_chars} characters")

    # Optional private words that must never reach the public repo. The file is not committed.
    denylist = ROOT / ".denylist"
    if denylist.exists():
        words = [w.strip().lower() for w in denylist.read_text(encoding="utf-8").splitlines() if w.strip()]
        for path in ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts and path != denylist:
                body = path.read_text(encoding="utf-8", errors="ignore").lower()
                errors += [f"{path.relative_to(ROOT)}: contains a denied word" for w in words if w in body]

    for error in errors:
        print(error)
    print(f"{auto} model-invoked ({auto_chars} description characters), {user} user-invoked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
