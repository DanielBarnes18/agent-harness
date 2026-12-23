# Fan out

- Give every worker the same prompt: the task, constraints and where to write.
- Prefer different model providers. In T3 Code, use `delegate_task` to start a child on another provider. Call `orchestrator_capabilities` first for the models that exist now. Do not hard-code model names.
- Without other providers, use fresh subagents. Without subagents, work in sequence.
- Workers that edit code each get their own git worktree. Workers never share an output path.
- Wait for all results. A missing result is reported, not replaced silently.
