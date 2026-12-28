"""Behavior tests for hooks/claude_guard.py and scripts/sync_configs.py."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import uuid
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
quiet = _load_module("quiet", "scripts/quiet.py")
imgpack = _load_module("imgpack", "scripts/imgpack.py")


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


def _assistant_tool(name: str, tool_input: dict) -> dict:
    return {
        "type": "assistant",
        "message": {"content": [{"type": "tool_use", "name": name, "input": tool_input}]},
    }


class TestClaudeGuard(unittest.TestCase):
    def test_blocks_polling_sleep_and_non_localhost_sleep_loops(self) -> None:
        r1 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "cd /tmp; sleep 15; date -u"}}
        )
        r2 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "Start-Sleep -Seconds 30"}}
        )
        r3 = claude_guard.handle_pre_tool_use(
            {
                "tool_name": "Bash",
                "tool_input": {"command": "for i in $(seq 1 40); do git log -1 && break; sleep 1; done"},
            }
        )
        for res in (r1, r2, r3):
            assert res is not None
            self.assertEqual(res["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn("Do not shorten sleep", res["hookSpecificOutput"]["permissionDecisionReason"])

    def test_allows_short_readiness_sleep_localhost_loop_and_heredoc(self) -> None:
        r1 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "node server.js & sleep 2 && curl http://localhost:3000"}}
        )
        r2 = claude_guard.handle_pre_tool_use(
            {
                "tool_name": "Bash",
                "tool_input": {
                    "command": "for i in $(seq 20); do curl -sf http://127.0.0.1:4173 && break; sleep 1; done"
                },
            }
        )
        r3 = claude_guard.handle_pre_tool_use(
            {"tool_name": "Bash", "tool_input": {"command": "cat > run.sh <<'EOF'\nsleep 60\nEOF"}}
        )
        self.assertIsNone(r1)
        self.assertIsNone(r2)
        self.assertIsNone(r3)

    def test_blocks_repeated_image_read_and_resets_after_compaction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = pathlib.Path(tmp) / "session.jsonl"
            _write_transcript(
                tr,
                [
                    _assistant_tool("Read", {"file_path": "C:\\work\\a.png"}),
                    _assistant_tool("Read", {"file_path": "c:/work/a.png"}),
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
            self.assertIn("Agent tool", res["hookSpecificOutput"]["permissionDecisionReason"])

            _write_transcript(
                tr,
                [
                    _assistant_tool("Read", {"file_path": "C:\\work\\a.png"}),
                    _assistant_tool("Read", {"file_path": "C:\\work\\a.png"}),
                    {"isCompactSummary": True, "type": "user"},
                    _assistant_tool("Read", {"file_path": "C:\\work\\a.png"}),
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

    def test_blocks_unbounded_large_data_file_read_but_allows_limited_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            big_log = pathlib.Path(tmp) / "build.log"
            big_log.write_text("x" * 70_000, encoding="utf-8")
            blocked = claude_guard.handle_pre_tool_use({"tool_name": "Read", "tool_input": {"file_path": str(big_log)}})
            allowed = claude_guard.handle_pre_tool_use(
                {"tool_name": "Read", "tool_input": {"file_path": str(big_log), "limit": 80}}
            )
            assert blocked is not None
            self.assertEqual(blocked["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIsNone(allowed)

    def test_exempts_subagents_from_image_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sub_dir = pathlib.Path(tmp) / "subagents"
            sub_dir.mkdir()
            tr = sub_dir / "agent-1.jsonl"
            _write_transcript(tr, [_assistant_tool("Read", {"file_path": "C:\\work\\a.png"})] * 5)
            res = claude_guard.handle_pre_tool_use(
                {
                    "tool_name": "Read",
                    "transcript_path": str(tr),
                    "tool_input": {"file_path": "C:\\work\\a.png"},
                }
            )
            self.assertIsNone(res)

    def test_nudges_repeated_webfetch_to_subagent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = pathlib.Path(tmp) / "session.jsonl"
            _write_transcript(
                tr,
                [
                    _assistant_tool("WebFetch", {"url": "https://example.com/1"}),
                    _assistant_tool("WebFetch", {"url": "https://example.com/2"}),
                ],
            )
            res = claude_guard.handle_pre_tool_use(
                {"tool_name": "WebFetch", "transcript_path": str(tr), "tool_input": {"url": "https://example.com/3"}}
            )
            assert res is not None
            self.assertIn("Agent subagent", res["hookSpecificOutput"]["additionalContext"])

    def test_session_start_compact_reanchors_decision_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "PLAN.md").write_text("# Plan\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
            res = claude_guard.handle_session_start({"cwd": str(root)})
            assert res is not None
            msg = res["hookSpecificOutput"]["additionalContext"]
            self.assertIn("PLAN.md", msg)
            self.assertIn("AGENTS.md", msg)
            self.assertIn("continue unattended", msg)

    def test_post_tool_use_does_not_tell_unattended_agent_to_stop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = pathlib.Path(tmp) / "big-session.jsonl"
            pad = {"type": "user", "message": {"content": "x" * 210_000}}
            _write_transcript(tr, [pad, _assistant_usage(165_000)])
            sid = f"test-post-{uuid.uuid4().hex}"
            res = claude_guard.handle_post_tool_use({"session_id": sid, "transcript_path": str(tr)})
            assert res is not None
            msg = res["hookSpecificOutput"]["additionalContext"]
            self.assertIn("keep working", msg)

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
    def test_claude_sync_preserves_custom_overrides_upgrades_prior_defaults_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings_path = pathlib.Path(tmp) / "settings.json"
            settings_path.write_text(
                json.dumps(
                    {
                        "autoUpdatesChannel": "latest",
                        "env": {
                            "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "55",
                            "BASH_MAX_OUTPUT_LENGTH": "12000",
                        },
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
            self.assertEqual(data["env"]["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"], "55")
            self.assertEqual(data["env"]["BASH_MAX_OUTPUT_LENGTH"], "10000")
            self.assertEqual(data["env"]["ENABLE_TOOL_SEARCH"], "true")
            self.assertEqual(len(data["hooks"]["SessionStart"]), 1)
            self.assertEqual(len(data["hooks"]["PreToolUse"]), 2)

    def test_codex_sync_places_keys_before_tables_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "config.toml"
            cfg.write_text('[profiles.fast]\nmodel = "gpt-mini"\n', encoding="utf-8")
            sync_configs.sync_codex_config(cfg)
            sync_configs.sync_codex_config(cfg)
            text = cfg.read_text(encoding="utf-8")
            self.assertEqual(text.count(sync_configs.CODEX_BEGIN), 1)
            self.assertNotIn("model_reasoning_effort", text)
            self.assertIn("compact_prompt =", text)
            self.assertLess(text.index("tool_output_token_limit"), text.index("[profiles.fast]"))


class TestQuietRunner(unittest.TestCase):
    def test_passing_command_prints_single_ok_line(self) -> None:
        code, msg = quiet.run_quiet([sys.executable, "-c", "print('NOISY_' + 'OUTPUT\\n' * 10)"])
        self.assertEqual(code, 0)
        self.assertEqual(len(msg.splitlines()), 1)
        self.assertTrue(msg.startswith("OK ("))
        self.assertNotIn("NOISY_OUTPUT", msg)

    def test_failing_command_strips_ansi_and_writes_full_log(self) -> None:
        script = "import sys; print('\\x1b[31mERROR: boom\\x1b[0m'); sys.exit(1)"
        code, msg = quiet.run_quiet([sys.executable, "-c", script])
        self.assertEqual(code, 1)
        self.assertIn("ERROR: boom", msg)
        self.assertNotIn("\x1b[", msg)
        self.assertIn("Full log:", msg)


class TestImgPack(unittest.TestCase):
    def test_packs_sheet_detects_blank_and_skips_unchanged_diff(self) -> None:
        from PIL import Image, ImageDraw

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            a = root / "a.png"
            b = root / "b.png"
            img_a = Image.new("RGB", (800, 600), color=(20, 40, 80))
            ImageDraw.Draw(img_a).rectangle([100, 100, 400, 300], fill=(240, 200, 50))
            img_a.save(a)
            Image.new("RGB", (800, 600), color=(255, 255, 255)).save(b)

            sheet, warnings = imgpack.build_contact_sheet([a, b], max_width=640)
            self.assertLessEqual(sheet.width, 640)
            self.assertTrue(any("blank/solid frame" in w for w in warnings))

            out1 = root / "sheet1.jpg"
            sheet.save(out1, format="JPEG", quality=82)
            with Image.open(out1) as saved:
                pct, bbox, size_changed = imgpack.diff_images(saved, saved)
            self.assertEqual(pct, 0.0)
            self.assertIsNone(bbox)
            self.assertFalse(size_changed)

            # Mutate a region and verify diff crop captures it.
            changed = sheet.copy()
            ImageDraw.Draw(changed).rectangle([50, 50, 150, 150], fill=(255, 0, 0))
            pct2, bbox2, _ = imgpack.diff_images(changed, sheet)
            self.assertGreater(pct2, 0.0)
            assert bbox2 is not None
            crop_path = root / "crop.jpg"
            imgpack.save_diff_crop(changed, bbox2, crop_path, quality=82)
            self.assertTrue(crop_path.is_file())


if __name__ == "__main__":
    unittest.main()
