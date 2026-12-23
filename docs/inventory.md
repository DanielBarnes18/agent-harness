# Skill inventory and proposed verdicts

Verdicts come from names and descriptions. Read the skill body before you make a merge final.

- `> name`: fold into that target skill
- `rule`: one line in the global AGENTS.md
- `later`: do not install now
- `drop`: not for this harness

## Built skill set

| Skill | Invocation | Purpose |
|---|---|---|
| tdd | auto | Test-first loop and behaviour tests |
| debugging | auto | Root-cause loop for hard bugs |
| review-diff | auto | Review a diff against standards and spec |
| codebase-design | auto | Modules, types, domain language |
| prove-it | auto | Prove it works before saying done |
| research | auto | Primary-source investigation |
| measure-performance | auto | Trustworthy benchmarks and profiling |
| fast-tests | auto | Keep the test suite fast (yours) |
| django-migrations | auto | Safe ORM migrations (yours) |
| svelte | auto | Svelte docs and autofixer (yours) |
| design | auto | Router: layout, type, colour, polish, accessibility, copy |
| motion | auto | Router: build and review animation and gestures |
| diagram | auto | Diagrams |
| writing | auto | Prose for humans, ASD-STE100 |
| writing-for-agents | auto | Skills and instruction files |
| grill | user | Interview me about a plan |
| spec | user | Turn the talk into a spec |
| tickets | user | Split a spec into tickets |
| implement | user | Build from spec or tickets |
| arena | user | Several candidates, pick and graft |
| interrogate | user | Cross-model adversarial review |
| explain | user | How and why code works |
| catch-up | user | Restate, recap, plain words |
| handoff | user | Pass work to another agent |
| retro | user | Turn friction into harness changes |
| prototype | user | Several throwaway variants |
| ui-audit | user | Stress, viewport and UX review of a UI |

## mattpocock/skills @ 688f28b

| Skill | Upstream invocation | Verdict | What it says it does |
|---|---|---|---|
| ask-matt | user | drop | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| review-diff | auto | > review-diff | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standard |
| codebase-design | auto | > codebase-design | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module' |
| diagnosing-bugs | auto | > debugging | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug t |
| domain-modeling | auto | > codebase-design | Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or edi |
| grill-with-docs | user | > grill | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as  |
| implement | user | > implement | Implement a piece of work based on a spec or set of tickets. |
| implement-spec | user | > implement | Implement the result of /to-spec and /to-tickets in code. |
| improve-codebase-architecture | user | > codebase-design | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill throug |
| pr | auto | rule | Use when writing a PR body. |
| prototype | auto | > prototype | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whe |
| research | auto | > research | Investigate a question against high-trust primary sources and capture the findings as a Markdown fil |
| retro | user | > retro | Conduct a retrospective on a coding session. |
| setup-matt-pocock-skills | user | drop | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, a |
| tdd | auto | > tdd | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions  |
| to-spec | user | > spec | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, |
| to-tickets | user | > tickets | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring  |
| triage | user | later | Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if n |
| wayfinder | user | later | Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets |
| wizard | auto | later | Generate an interactive bash wizard that walks a human through steps only they can perform. Use when |
| claude-handoff | user | > handoff | Hand the current conversation off to a fresh background agent that picks up the work immediately. |
| ea | user | drop | Your executive assistant: hand it anything, it remembers what it learns, and you never manage its co |
| loop-me | user | drop | Grill me about specs for the workflows I want to build, within this workspace. |
| perfect-docs | auto | later | The target state for a library's documentation site: quick starts, Learn, Guides and Reference, one  |
| setup-ts-deep-modules | user | drop | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, with implementation |
| software-factory | user | later | Shared language for designing a software factory: the tasks it runs and the services it plugs into. |
| writing-beats | user | drop | Writing, exploit; assemble raw material into a journey of beats, grounding each term before a beat l |
| writing-fragments | user | drop | Writing, explore: mine raw fragments, no structure yet. |
| writing-shape | user | drop | Writing, exploit: shape raw material into an article, paragraph by paragraph. |
| git-guardrails-claude-code | auto | drop | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, branch -D, etc. |
| migrate-to-shoehorn | auto | drop | Migrate test files from `as` type assertions to @total-typescript/shoehorn. Use when user mentions s |
| scaffold-exercises | auto | drop | Create exercise directory structures with sections, problems, solutions, and explainers that pass li |
| grill-me | user | > grill | A relentless interview to sharpen a plan or design. |
| grilling | auto | > grill | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test  |
| handoff | user | > handoff | Compact the current conversation into a handoff document for another agent to pick up. |
| teach | user | later | Teach the user a new skill or concept, within this workspace. |
| to-questionnaire | user | later | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| wait-what | user | > catch-up | Stop. That last message did not land: re-pitch it. |
| writing-for-agents | auto | > writing-for-agents | Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE. |

## cursor/plugins pstack @ 200f831

| Skill | Upstream invocation | Verdict | What it says it does |
|---|---|---|---|
| reproduce-and-fix-issues | user | drop | Reproduce triaged Slack bugs through a configured app-control adapter, verify existing fixes, and op |
| setup-benny | user | drop | Configure Benny and prepare its triage and repro automations. Use when installing Benny or changing  |
| triage-issue-reports | user | drop | Triage Slack issue reports with one thread-only verdict, evidence review, cause-aware routing, track |
| architect | user | > codebase-design | Sketch types, signatures, and module structure before code, then stay in the loop while implementati |
| arena | user | > arena | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers i |
| automate-me | user | later | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/capture my preferences or  |
| benchmark-checklist | user | > measure-performance | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the w |
| blast-radius | user | > review-diff | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fa |
| bro | user | > catch-up | Restate the last message in plain human language, with no jargon. |
| correct | user | > retro | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture  |
| create-formal-verification-skill | user | later | Generate a project-local skill that formally verifies the code where a bug costs the most and tests  |
| create-verification-skill | user | > prove-it | Generate a project-local verification skill that drives your app the way a user does — any language, |
| figure-it-out | user | later | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part c |
| how | user | > explain | Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership  |
| in-your-own-words | user | > catch-up | Restate in your own words what you think the user's goals are and what problem they're trying to sol |
| arena | user | Several candidates, pick and graft |
| interrogate | user | > interrogate | Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stres |
| ketchup | user | > catch-up | Catch the user up on what changed in this chat since their last message, in plain words and small vi |
| ketchup-video | user | drop | Catch the user up like /ketchup, with a short subtitled video of slides for what happened and the wa |
| maintain-formal-verification-skill | user | later | Bring a project's formal verification back in line with the code after the code changes: find the co |
| maintain-verification-skill | user | > prove-it | Periodic pass that keeps a project's verification skill and feature map honest: parallel source read |
| make-bot-ui | user | drop | Use when building a custom UI (page, dashboard, buttons) that should wake a Grok Bot over a webhook, |
| no-comments | user | > review-diff | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. |
| no-prose | user | > retro | Audit unstructured agent-facing prose, replace enforceable rules with code, types, lints, and tests, |
| poteto-help | user | drop | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook, or principle for a |
| poteto-mode | user | drop | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple  |
| principle-attack-the-premise | user | later | Apply when two or more fixes that share one premise have failed the same gate. Write the premise dow |
| principle-boundary-discipline | user | > codebase-design | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system bo |
| principle-build-the-lever | user | rule | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the to |
| principle-encode-lessons-in-structure | user | rule | Apply when you catch yourself writing the same instruction a second time, or notice a recurring corr |
| principle-exhaust-the-design-space | user | later | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase |
| principle-experience-first | user | rule | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation  |
| principle-explain-the-number | user | > measure-performance | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup,  |
| principle-fix-root-causes | user | rule | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it th |
| principle-foundational-thinking | user | > codebase-design | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature  |
| principle-guard-the-context-window | user | rule | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route |
| principle-laziness-protocol | user | rule | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal thre |
| principle-make-operations-idempotent | user | later | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, |
| principle-migrate-callers-then-delete-legacy-apis | user | later | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete  |
| principle-minimize-reader-load | user | rule | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, |
| principle-model-the-domain | user | > codebase-design | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across  |
| principle-never-block-on-the-human | user | rule | Apply when tempted to ask 'should I do X?' on reversible work. |
| principle-outcome-oriented-execution | user | later | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target  |
| principle-prove-it-works | user | rule | Apply after completing a task, before declaring done. Verify against the real artifact (run the feat |
| principle-redesign-from-first-principles | user | later | Apply when integrating a new requirement into an existing design. |
| principle-separate-before-serializing-shared-state | user | later | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate t |
| principle-sequence-verifiable-units | user | later | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits an |
| principle-subtract-before-you-add | user | rule | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and |
| principle-test-behavior-not-implementation | user | rule | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the  |
| principle-type-system-discipline | user | > codebase-design | Apply when designing types, reviewing a function signature, or writing code in any statically-typed  |
| recall | user | later | Reconstruct your recent working context from your own chat history, live state, and the shared recor |
| reflect | user | > retro | Mine the active transcript for durable learnings and route each to a concrete edit on an existing sk |
| reframe | user | later | Teach the expert words for what the operator is building, borrow words from neighboring fields that  |
| setup-pstack | auto | drop | Configure which models pstack uses per role and at what reasoning budget. Detects your available mod |
| sharpen | user | later | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |
| show-me-your-work | user | > prove-it | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per dec |
| statechart | user | later | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report shortest bug paths for  |
| swarm | user | later | Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or para |
| tdd | user | > tdd | Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bu |
| teach | user | > explain | Explain a body of work plainly so a person actually understands it. Runs the `how` and `why` skills  |
| technical-writing | user | > writing | Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instru |
| typescript-best-practices | user | > codebase-design | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| unslop | user | > writing | Cut AI tells from any writing. |
| why | user | > explain | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, o |

## emilkowalski/skills @ 82d613b

| Skill | Upstream invocation | Verdict | What it says it does |
|---|---|---|---|
| animate | auto | > motion | Build an animation from scratch, making the decisions in the order that determines whether it feels  |
| animate-expo | auto | later | Build animations in React Native and Expo, making the decisions in the order that determines whether |
| animation-performance | auto | > motion | Keep web animations inside the frame budget — animate composite-only properties, keep motion off the |
| animation-vocabulary | auto | > motion | Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its  |
| apple-design | auto | > design | Apple's approach to interface design and fluid, physical motion, translated for the web. Use when bu |
| ask-emil | user | drop | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| ask-sonner | auto | later | Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() c |
| break-ui | auto | > ui-audit | Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-lette |
| choreograph | auto | > motion | Coordinate several elements that animate together — decide what moves, in what order, how much they  |
| emil-design-eng | auto | > design | Emil Kowalski's design-engineering philosophy for UI polish, component design, animation decisions,  |
| find-animation-opportunities | auto | > motion | Search a codebase or UI for places that don't animate but should, and reject everything that shouldn |
| fix-layout-shift | auto | > design | Find and fix every layout shift in an app — content that jumps when fonts, images, or data arrive, b |
| gestures | auto | > motion | Build drag, swipe, and sheet interactions that track the finger 1:1 and stay interruptible. Use when |
| improve-animations | auto | > motion | Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized |
| interrupt-ui | auto | > motion | Make every animation interruptible — interrupt each one halfway, find the ones that jump, restart, i |
| learn-taste | user | > retro | Turn a session's design corrections into rules, with their why, in DESIGN.md, a project skill, or a  |
| mobile-native | auto | > design | Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate "a website in |
| pick-ui-library | user | > design | Pick the library for a frontend task from a curated list — primitives, toasts, drawers, command menu |
| prototype | user | > prototype | Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual pic |
| remove-animations | auto | > motion | Find the animations an interface doesn't need and remove them — motion on keyboard actions, high-fre |
| review-animations | user | > motion | Reviews animation and motion code against a high craft bar derived from Emil Kowalski's design engin |
| ui-research | auto | > design | Research a UI question before building — open the products, open-source components, and docs that so |
| write-swift | auto | later | How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachabl |

## jakubkrehel/skills @ 2c72762

| Skill | Upstream invocation | Verdict | What it says it does |
|---|---|---|---|
| afk | user | later | Works through a project while you're away, finding improvements and new ideas, building the best of  |
| better-accessibility | auto | > design | Reviews and fixes keyboard and focus behavior, ARIA, accessible names, forms, screen-reader announce |
| better-colors | auto | > design | Builds and checks color systems by generating palettes, naming semantic tokens, converting between f |
| better-interface | auto | > design | Reviews a screen, flow or whole interface across accessibility, layout, writing, typography, color,  |
| better-layout | auto | > design | Sets grouping, alignment, reading order, responsive structure and room for translated text, so a lay |
| better-motion | auto | > motion | Decides what should animate and builds it, with exact values for duration, easing, scale and distanc |
| better-typography | auto | > design | Sets and reviews how text renders, from the type scale and spacing to font features, wrapping, trunc |
| better-ui | auto | > design | Polishes surfaces and icons with exact values for border radius, optical alignment, shadows and icon |
| better-writing | auto | > design | Writes and reviews interface copy, from labels and errors to empty states and confirmations, so it m |
| break | user | > ui-audit | Renders a component you choose under every scenario that can reach it on a temporary page and stress |
| build-design | auto | > design | Builds UI from a Figma file or a design image so it matches the design, using the project's existing |
| explain-interface | user | > design | Explains how a website, a visual effect or an animation was built, from a live URL or a screenshot. |
| interface-review | user | > ui-audit | Reviews a branch, pull request or uncommitted change for the interface problems it introduced or reg |
| state-machine | user | > ui-audit | Renders every state of a component you choose on a throwaway page, with mock data and a switcher, so |
| upskill | user | > retro | Studies a project and your past agent sessions on it, proposes the skills, hooks and automations tha |
| variant | user | > prototype | Builds multiple variants of a component you're working on and helps you iterate and pick one. |
| viewport-audit | user | > ui-audit | Audits your app at every width from phone to desktop, fixes what breaks or looks awkward and saves a |

## cathrynlavery/diagram-design @ aadb033

| Skill | Upstream invocation | Verdict | What it says it does |
|---|---|---|---|
| diagram-design | auto | > diagram | Create branded architecture, architecture delta, IT current-state, flowchart, sequence, state machin |

## MengTo/Skills @ e822e1e

310 skills. All names were reviewed; descriptions for the UI, web design, workflow, Codex, media and illustration groups; a few bodies.

- Folded into `design`: no-ai-design-slop, audit-ai-design-slop, landing-page, pricing-page, build-awwwards-quality-sites, audit-reference-originality, design-first-ui-prompting.
- Folded into `motion`: animation-systems, optimize-web-animations.
- Folded into `arena`, `prove-it`, `ui-audit`, `writing-for-agents`: iterate-until-verified, workflow-score-to-target, workflow-progress-screenshots, web-technique-to-skill.
- Visual effects (web design, UI, 3D): linked in `skills/design/references/technique-shelf.md`, loaded only on request.
- Left out: game, video, illustration, media and Mac skills, and project-specific workflows.
