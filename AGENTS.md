# Harness repository

This repo holds the global rules and skills for all projects on this machine.

- Global rules: `global/AGENTS.md`. Keep it under 70 lines.
- Skills: `skills/<name>/SKILL.md`. One flat folder per skill.
- Before you edit a skill or a rules file, use the `writing-for-agents` skill.
- After an edit, run `python scripts/check.py`. After you add, remove or rename a skill, run `scripts/sync.ps1`.
- The repo is public. Never add company names, internal code, personal data or secrets.
- Third-party ideas need an entry in `sources.toml`. Write in your own words.
