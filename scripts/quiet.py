"""Run a command quietly on pass and concisely on failure.

Usage:
    python scripts/quiet.py -- <command> [args...]

On exit code 0: prints one summary line (status and elapsed time).
On non-zero exit: strips ANSI escapes, writes the full log to a temp file,
and prints the concise failure tail plus the log path.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import tempfile
import time

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
MAX_FAILURE_LINES = 80


def clean_output(text: str) -> list[str]:
    stripped = ANSI_RE.sub("", text).replace("\r\n", "\n").replace("\r", "\n")
    return [line.rstrip() for line in stripped.splitlines() if line.strip()]


def run_quiet(cmd: list[str], max_lines: int = MAX_FAILURE_LINES) -> tuple[int, str]:
    start = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace", check=False)
    elapsed = time.monotonic() - start
    label = " ".join(cmd)

    if proc.returncode == 0:
        return 0, f"OK ({elapsed:.1f}s): {label}"

    combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
    lines = clean_output(combined)
    log_path = pathlib.Path(tempfile.gettempdir()) / f"quiet-fail-{int(time.time() * 1000)}.log"
    log_path.write_text(combined, encoding="utf-8", errors="replace")

    if len(lines) > max_lines:
        head = lines[: max_lines // 2]
        tail = lines[-(max_lines - len(head)) :]
        shown = [*head, f"... ({len(lines) - max_lines} lines omitted; full log: {log_path})", *tail]
    else:
        shown = lines

    header = f"FAIL (exit {proc.returncode}, {elapsed:.1f}s): {label}\nFull log: {log_path}"
    body = "\n".join(shown)
    return proc.returncode, f"{header}\n{body}" if body else header


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "--":
        args = args[1:]
    if not args:
        sys.stderr.write("Usage: python scripts/quiet.py -- <command> [args...]\n")
        return 2
    code, message = run_quiet(args)
    sys.stdout.write(message + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
