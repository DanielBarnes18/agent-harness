"""Behavior tests for hooks/claude_guard.py and scripts/sync_configs.py."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from types import ModuleType

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


claude_guard = _load_module("claude_guard", "hooks/claude_guard.py")
sync_configs = _load_module("sync_configs", "scripts/sync_configs.py")


def _write_transcript(path: pathlib.Path, entries: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


def _assistant_usage(
    cache_read: int,
    cache_write: int = 0,
    inp: int = 100,
    ts: str = "2026-12-28T10:00:00Z",
) -> dict:
    return {
        "type": "assistant",
        "timestamp": ts,
        "message": {
            "usage": {
                "input_tokens": inp,
                "cache_read_input_tokens": cache_read,
                "cache_creation_input_tokens": cache_write,
            }
        },
    }


def _assistant_read(file_path: str) -> dict:
    return {
        "type": "assistant",
        "message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": file_path}}]},
    }


class TestClaudeGuard(unittest.TestCase):
    def test_blocks_long_polling_sleep(self) -> None:
        res = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "cd /tmp; sleep 60; date -u"}}
        )
        assert res is not None
        self.assertEqual(res["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_blocks_powershell_start_sleep(self) -> None:
        res = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "Start-Sleep -Seconds 30"}}
        )
        assert res is not None
        self.assertEqual(res["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_allows_short_readiness_sleep_and_heredoc(self) -> None:
        res1 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "node server.js & sleep 2 && curl http://localhost:3000"}}
        )
        res2 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "cat > run.sh <<'EOF'\nsleep 60\nEOF"}}
        )
        self.assertIsNone(res1)
        self.assertIsNone(res2)

    def test_blocks_repeated_image_read_and_resets_after_compaction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = pathlib.Path(tmp) / "session.jsonl"
            _write_transcript(
                tr,
                [
                    _assistant_read("C:\\work\\a.png"),
                    _assistant_read("c:/work/a.png"),
                ],
            )
            res = claude_guard.handle_pre_tool_use(
                {
                    "tool_name": "Read",
                    "transcript_path": str(tr),
                    "tool_input": {"file_path": "/c/work/a.png"},
                }
            )
            assert res is not None
            self.assertEqual(res["hookSpecificOutput"]["permissionDecision"], "deny")

            _write_transcript(
                tr,
                [
                    _assistant_read("C:\\work\\a.png"),
                    _assistant_read("C:\\work\\a.png"),
                    {"isCompactSummary": True, "type": "user"},
                    _assistant_read("C:\\work\\a.png"),
                ],
            )
            res_after = claude_guard.handle_pre_tool_use(
                {
                    "tool_name": "Read",
                    "transcript_path": str(tr),
                    "tool_input": {"file_path": "C:\\work\\a.png"},
                }
            )
            self.assertIsNone(res_after)

    def test_exempts_subagents_from_image_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sub_dir = pathlib.Path(tmp) / "subagents"
            sub_dir.mkdir()
            tr = sub_dir / "agent-1.jsonl"
            _write_transcript(tr, [_assistant_read("C:\\work\\a.png")] * 5)
            res = claude_guard.handle_pre_tool_use(
                {
                    "tool_name": "Read",
                    "transcript_path": str(tr),
                    "tool_input": {"file_path": "C:\\work\\a.png"},
                }
            )
            self.assertIsNone(res)

    def test_warns_on_stale_resume_and_high_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = pathlib.Path(tmp) / "session.jsonl"
            _write_transcript(tr, [_assistant_usage(165_000, ts="2026-12-28T10:00:00Z")])
            now = 1798459200.0
            res = claude_guard.handle_user_prompt_submit({"transcript_path": str(tr)}, now_epoch=now)
            assert res is not None
            msg = res["hookSpecificOutput"]["additionalContext"]
            self.assertIn("Stale session", msg)
            self.assertIn("165,100", msg)

    def test_cli_handles_utf8_bom_stdin(self) -> None:
        payload = '\ufeff{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"sleep 60"}}'
        proc = subprocess.run(
            [sys.executable, str(ROOT / "hooks" / "claude_guard.py")],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        out = json.loads(proc.stdout)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")


class TestSyncConfigs(unittest.TestCase):
    def test_claude_sync_preserves_user_keys_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings_path = pathlib.Path(tmp) / "settings.json"
            settings_path.write_text(
                json.dumps(
                    {
                        "autoUpdatesChannel": "latest",
                        "env": {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "60"},
                        "hooks": {
                            "PreToolUse": [
                                {"matcher": "Write", "hooks": [{"type": "command", "command": "echo custom"}]}
                            ]
                        },
                    }
                ),
                encoding="utf-8",
            )
            sync_configs.sync_claude_settings(settings_path, ROOT)
            sync_configs.sync_claude_settings(settings_path, ROOT)
            data = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(data["autoUpdatesChannel"], "latest")
            self.assertEqual(data["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "60")
            self.assertEqual(data["env"]["CLAUDE_CODE_DISABLE_1M_CONTEXT"], "1")
            pre = data["hooks"]["PreToolUse"]
            self.assertEqual(len(pre), 2)
            self.assertEqual(pre[0]["hooks"][0]["command"], "echo custom")

    def test_codex_sync_places_keys_before_tables_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "config.toml"
            cfg.write_text('[profiles.fast]\nmodel = "gpt-mini"\n', encoding="utf-8")
            sync_configs.sync_codex_config(cfg)
            sync_configs.sync_codex_config(cfg)
            text = cfg.read_text(encoding="utf-8")
            self.assertEqual(text.count(sync_configs.CODEX_BEGIN), 1)
            self.assertLess(text.index("tool_output_token_limit"), text.index("[profiles.fast]"))


if __name__ == "__main__":
    unittest.main()
