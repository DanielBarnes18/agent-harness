"""Check that Claude picks the right skill for each prompt. Uses model quota.

python scripts/eval_triggers.py [--model NAME] [--only SKILL]
"""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def first_skill(prompt: str, model: str | None, cwd: str) -> str | None:
    claude = shutil.which("claude")
    if not claude:
        sys.exit("claude is not on PATH")
    command = [
        claude,
        "-p",
        prompt,
        "--output-format",
        "stream-json",
        "--verbose",
        "--no-session-persistence",
    ]
    if model:
        command += ["--model", model]
    process = subprocess.Popen(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
    )
    assert process.stdout  # stdout=PIPE
    calls = 0
    try:
        for line in process.stdout:
            event = json.loads(line)
            if event.get("type") == "result":
                return None
            if event.get("type") != "assistant":
                continue
            for block in event["message"]["content"]:
                if block.get("type") != "tool_use":
                    continue
                if block["name"] == "Skill":
                    return block["input"].get("skill")
                calls += 1
                if calls >= 4:  # it started work without a skill
                    return None
        return None
    finally:
        process.kill()
        process.wait()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model")
    parser.add_argument("--only")
    args = parser.parse_args()
    cases = json.loads((ROOT / "evals" / "triggers.json").read_text(encoding="utf-8"))
    failed = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as cwd:
        for case in cases:
            if args.only and case["skill"] != args.only:
                continue
            got = first_skill(case["prompt"], args.model, cwd)
            passed = (got == case["skill"]) == case["fire"]
            failed += not passed
            print(f"{'PASS' if passed else 'FAIL'}  {case['skill']:22} fire={case['fire']!s:5} got={got}")
    print(f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
