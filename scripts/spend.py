"""Audit local Claude Code and Codex logs for prompt-cache and context waste."""

from __future__ import annotations

import argparse
import collections
import contextlib
import datetime
import json
import pathlib
import re
import time

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
SLEEP_RE = re.compile(
    r"(?:^|[;\n]|&&|\|\|)\s*(?:sleep\s+(\d+(?:\.\d+)?)|start-sleep\s+(?:-(?:seconds|s)\s+)?(\d+(?:\.\d+)?))\b",
    re.IGNORECASE,
)


def _bucket(tokens: int) -> str:
    if tokens < 100_000:
        return "<100k"
    if tokens < 150_000:
        return "100k-150k"
    if tokens < 200_000:
        return "150k-200k"
    if tokens < 350_000:
        return "200k-350k"
    if tokens < 500_000:
        return "350k-500k"
    return "500k+"


def _has_long_sleep(command: str) -> bool:
    head = command.split("<<", 1)[0]
    for m in SLEEP_RE.finditer(head):
        val = m.group(1) or m.group(2)
        try:
            if float(val) >= 15:
                return True
        except ValueError:
            pass
    return False


def audit_claude(since_epoch: float) -> None:
    root = pathlib.Path.home() / ".claude" / "projects"
    if not root.exists():
        print("Claude Code: no logs found")
        return

    buckets_turns = collections.Counter()
    buckets_cr = collections.Counter()
    cw_cat = collections.Counter()
    cw_events = collections.Counter()
    models = collections.Counter()
    tool_chars = collections.Counter()
    tool_images = collections.Counter()
    sleep_polls = 0
    sub_turns = tot_turns = 0
    sub_cr = tot_cr = tot_cw = 0
    sim_5m_w = sim_5m_r = sim_1h_w = sim_1h_r = 0
    file_count = 0

    for path in root.rglob("*.jsonl"):
        if path.stat().st_mtime < since_epoch:
            continue
        file_count += 1
        is_sub = "subagents" in path.parts
        id_to_tool: dict[str, str] = {}
        seen_msg: dict[str, tuple[float | None, str, dict]] = {}

        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts_epoch = None
            ts_str = obj.get("timestamp")
            if isinstance(ts_str, str):
                with contextlib.suppress(ValueError):
                    ts_epoch = datetime.datetime.fromisoformat(ts_str).timestamp()
            msg = obj.get("message") or {}
            content = msg.get("content")
            if isinstance(content, list):
                for block in content:
                    if not isinstance(block, dict):
                        continue
                    bt = block.get("type")
                    if bt == "tool_use":
                        tid = block.get("id")
                        nm = str(block.get("name", "?"))
                        if tid:
                            id_to_tool[tid] = nm
                        if nm == "Bash" and _has_long_sleep(str((block.get("input") or {}).get("command", ""))):
                            sleep_polls += 1
                    elif bt == "tool_result":
                        tname = id_to_tool.get(block.get("tool_use_id", ""), "unknown")
                        c = block.get("content")
                        if isinstance(c, str):
                            tool_chars[tname] += len(c)
                        elif isinstance(c, list):
                            for item in c:
                                if isinstance(item, dict) and item.get("type") == "image":
                                    tool_images[tname] += 1
                                elif isinstance(item, dict) and item.get("type") == "text":
                                    tool_chars[tname] += len(item.get("text", ""))
                                else:
                                    tool_chars[tname] += len(json.dumps(item))
                        elif c is not None:
                            tool_chars[tname] += len(json.dumps(c))
            if obj.get("type") == "assistant" and msg.get("usage"):
                mid = msg.get("id") or f"idx_{len(seen_msg)}"
                seen_msg[mid] = (ts_epoch, str(msg.get("model", "unknown")), msg["usage"])

        ordered = sorted(seen_msg.values(), key=lambda x: x[0] or 0)
        prev_ts = None
        prev_ctx = 0
        for i, (ts, model, u) in enumerate(ordered):
            inp = int(u.get("input_tokens", 0))
            cr = int(u.get("cache_read_input_tokens", 0))
            cw = int(u.get("cache_creation_input_tokens", 0))
            ctx = inp + cr + cw
            gap = (ts - prev_ts) if (ts and prev_ts) else 0.0

            tot_turns += 1
            tot_cr += cr
            tot_cw += cw
            models[model] += 1
            if is_sub:
                sub_turns += 1
                sub_cr += cr
            bkt = _bucket(ctx)
            buckets_turns[bkt] += 1
            buckets_cr[bkt] += cr

            if i == 0:
                cw_cat["turn_0_init"] += cw
                cw_events["turn_0_init"] += 1
                sim_5m_w += ctx
                sim_1h_w += ctx
            else:
                compacted = prev_ctx > 0 and ctx < prev_ctx * 0.75
                delta = max(0, ctx - prev_ctx)
                if compacted:
                    cw_cat["compaction"] += cw
                    cw_events["compaction"] += 1
                    sim_5m_w += ctx
                    sim_1h_w += ctx
                else:
                    if gap > 3600 and cw > 20_000:
                        cw_cat["stale_resume_gt_1h"] += cw
                        cw_events["stale_resume_gt_1h"] += 1
                    else:
                        cw_cat["incremental_append"] += cw
                        cw_events["incremental_append"] += 1
                    if gap > 300:
                        sim_5m_w += ctx
                    else:
                        sim_5m_w += delta
                        sim_5m_r += prev_ctx
                    if gap > 3600:
                        sim_1h_w += ctx
                    else:
                        sim_1h_w += delta
                        sim_1h_r += prev_ctx
            prev_ts = ts
            prev_ctx = ctx

    print(f"Claude Code ({file_count} files, {tot_turns:,} turns)")
    print(
        f"  Cache reads: {tot_cr:,} | Cache writes: {tot_cw:,} | Subagent turns: {sub_turns:,} ({100 * sub_turns / max(tot_turns, 1):.1f}%)"
    )
    print(f"  Models: {dict(models.most_common(5))}")
    print(f"  Images read: {sum(tool_images.values()):,} | Polling sleeps (>=15s): {sleep_polls:,}")
    print("  Context buckets (cache read share):")
    for bkt in ("<100k", "100k-150k", "150k-200k", "200k-350k", "350k-500k", "500k+"):
        print(
            f"    {bkt:10s}  {buckets_turns[bkt]:5} turns  {100 * buckets_cr[bkt] / max(tot_cr, 1):5.1f}%  ({buckets_cr[bkt]:13,})"
        )
    print("  Cache write breakdown:")
    for key in ("incremental_append", "stale_resume_gt_1h", "compaction", "turn_0_init"):
        print(
            f"    {key:20s}  {cw_events[key]:5} turns  {100 * cw_cat[key] / max(tot_cw, 1):5.1f}%  ({cw_cat[key]:11,})"
        )
    eq_5m = sim_5m_w * 1.25 + sim_5m_r * 0.10
    eq_1h = sim_1h_w * 2.00 + sim_1h_r * 0.10
    print(f"  TTL replay (base-input-eq): 1h={eq_1h:,.0f} vs 5m={eq_5m:,.0f} ({eq_5m / max(eq_1h, 1):.2f}x)")
    top_tools = sorted(tool_chars.items(), key=lambda x: -x[1])[:5]
    print("  Top text tool results:", ", ".join(f"{k}={v // 1000:,}k chars" for k, v in top_tools))


def audit_codex(since_epoch: float) -> None:
    root = pathlib.Path.home() / ".codex" / "sessions"
    if not root.exists():
        print("\nCodex: no logs found")
        return

    buckets_turns = collections.Counter()
    buckets_inp = collections.Counter()
    compactions = 0
    big_outputs = 0
    file_count = 0
    tot_inp = tot_cached = tot_out = tot_turns = 0

    for path in root.rglob("*.jsonl"):
        if path.stat().st_mtime < since_epoch:
            continue
        file_count += 1
        last_tot = None
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            t = obj.get("type")
            pl = obj.get("payload") or {}
            if t == "compacted":
                compactions += 1
            elif t == "response_item" and pl.get("type") in ("function_call_output", "custom_tool_call_output"):
                out = pl.get("output", "")
                sz = len(out) if isinstance(out, str) else len(json.dumps(out))
                if sz > 12_000:
                    big_outputs += 1
            elif t == "event_msg" and pl.get("type") == "token_count":
                info = pl.get("info") or {}
                lu = info.get("last_token_usage")
                tu = info.get("total_token_usage")
                if lu:
                    ctx = int(lu.get("input_tokens", 0))
                    bkt = _bucket(ctx)
                    buckets_turns[bkt] += 1
                    buckets_inp[bkt] += ctx
                    tot_turns += 1
                if tu:
                    last_tot = tu
        if last_tot:
            tot_inp += int(last_tot.get("input_tokens", 0))
            tot_cached += int(last_tot.get("cached_input_tokens", 0))
            tot_out += int(last_tot.get("output_tokens", 0))

    bkt_sum = sum(buckets_inp.values())
    print(f"\nCodex ({file_count} files, {tot_turns:,} turns)")
    print(
        f"  Input: {tot_inp:,} | Cached: {tot_cached:,} ({100 * tot_cached / max(tot_inp, 1):.1f}%) | "
        f"Output: {tot_out:,} | Compactions: {compactions} | Outputs >12k chars: {big_outputs}"
    )
    print("  Context buckets (input share):")
    for bkt in ("<100k", "100k-150k", "150k-200k", "200k-350k"):
        print(
            f"    {bkt:10s}  {buckets_turns[bkt]:5} turns  {100 * buckets_inp[bkt] / max(bkt_sum, 1):5.1f}%  ({buckets_inp[bkt]:13,})"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Claude Code and Codex cache usage.")
    parser.add_argument("--days", type=int, default=7, help="Look back N days (default: 7)")
    args = parser.parse_args()
    since = time.time() - args.days * 86_400
    print(f"Spend and cache audit, last {args.days} days\n")
    audit_claude(since)
    audit_codex(since)


if __name__ == "__main__":
    main()
