---
name: svelte
description: Write Svelte and SvelteKit code with current docs and the autofixer. Use for any .svelte, .svelte.ts or SvelteKit file.
---

# Svelte

Check the Svelte version in `package.json`. For Svelte 5, use runes and current syntax.

## With the Svelte MCP server

1. `list-sections`, then `get-documentation` for the parts you need.
2. Run `svelte-autofixer` on every component you write or change. Repeat until it reports no issues.

## Without it

```
npx -y @sveltejs/mcp list-sections
npx -y @sveltejs/mcp get-documentation 'svelte/$state'
npx -y @sveltejs/mcp svelte-autofixer 'src/routes/+page.svelte'
```

In PowerShell, keep the single quotes so `$state` is not expanded.

Then run `svelte-check`, ESLint, Prettier and the tests. `oxlint` checks only the `<script>` block of a `.svelte` file, so keep ESLint for these files.

## Habits

- Derive values with `$derived`. Use `$effect` only to talk to things outside Svelte.
- Load data in `load` functions, not in effects.
- Use form actions so forms work before JavaScript loads.
- Keep server secrets in server-only modules.

For UI quality, also use `design`. For movement, use `motion`.
