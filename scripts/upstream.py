"""List upstream files that changed since the commit recorded in sources.toml. Needs gh."""

import pathlib
import subprocess
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> None:
    sources = tomllib.loads((ROOT / "sources.toml").read_text(encoding="utf-8"))
    for source in sources["source"]:
        compare = f"repos/{source['repo']}/compare/{source['commit']}...HEAD"
        result = subprocess.run(
            ["gh", "api", compare, "--jq", ".files[].filename"], check=False, capture_output=True, text=True
        )
        print(f"\n{source['repo']} since {source['commit']}")
        if result.returncode:
            print(f"  could not compare: {result.stderr.strip()}")
            continue
        changed = [f for f in result.stdout.splitlines() if f.startswith(tuple(source["paths"]))]
        print("\n".join(f"  {f}" for f in changed) or "  no changes")


if __name__ == "__main__":
    main()
