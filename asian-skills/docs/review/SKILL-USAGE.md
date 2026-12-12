# Skill usage ranking

Counted from every Claude Code transcript under `~/.claude/projects` (16 projects, 183 transcript files including subagent transcripts) on 2026-12-12.
A use is either a `/command` typed by the user or a `Skill` tool call made by Claude. Repeated messages carried over into resumed sessions are counted once, and a typed `/grill-me` that Claude answered by loading `grilling` a few seconds later counts as one use, not two.

**Coverage:** transcripts only go back to 2026-11-11. Claude Code deletes older ones (default 30-day cleanup; `cleanupPeriodDays` is not set), so anything used before then is missing. Use on claude.ai or the desktop app is not included.

## Ranked, most to least used

Renamed skills are merged into one row (the old names are listed).

| # | Skill | Uses | Sessions | Source | Last used | Merged names |
|---|---|---|---|---|---|---|
| 1 | grilling | 25 | 24 | mattpocock-skills + Broduction project copy | 2026-12-12 | grill-me, mattpocock-skills:grilling, mattpocock-skills:grill-me |
| 2 | impeccable | 10 | 3 | user skill | 2026-12-11 | |
| 3 | loop | 10 | 2 | built-in | 2026-12-07 | 9 of the 10 are one loop firing repeatedly |
| 4 | frontend-design | 8 | 8 | frontend-design plugin | 2026-12-08 | |
| 5 | thermo-nuclear-code-quality-review | 3 | 2 | user skill | 2026-12-11 | |
| 6 | chrome-browser | 3 | 3 | anthropic-skills (built-in) | 2026-12-12 | |
| 7 | wireframe-writer | 3 | 3 | anthropic-skills | 2026-12-01 | |
| 8 | seo-audit | 3 | 3 | Broduction project skill | 2026-11-27 | |
| 9 | codebase-design | 2 | 2 | mattpocock-skills + Broduction project copy | 2026-12-07 | improve-codebase-architecture |
| 10 | wireframe-reviewer | 2 | 2 | anthropic-skills | 2026-12-01 | |
| 11 | code-review | 2 | 1 | Broduction project copy (mattpocock) | 2026-12-11 | |
| 12 | create-verification-skill | 2 | 1 | user skill | 2026-12-10 | |
| 13 | deslop (installed now as deslop-code, from cursor/plugins) | 2 | 1 | user skill | 2026-12-10 | |
| 14 | project | 2 | 2 | Broduction project skill | 2026-11-20 | |
| 15 | social-hook-writer | 1 | 1 | anthropic-skills | 2026-12-01 | |
| 16 | claude-seo:seo | 1 | 1 | claude-seo plugin | 2026-11-18 | |
| 17 | schedule | 1 | 1 | built-in | 2026-12-08 | |
| 18 | security-review | 1 | 1 | built-in | 2026-12-09 | |

## Built-in commands (not skills, for reference)

compact 29, model 9, advisor 3, clear 2, doctor 2, goal 2, autocompact 1, mcp 1.

## Installed but never used in the window

User skills (`~/.claude/skills`): afk, animate, animate-expo, animation-performance, animation-vocabulary, apple-design, ask-emil, ask-sonner, better-accessibility, better-colors, better-interface, better-layout, better-motion, better-typography, better-ui, better-writing, break, break-ui, build-design, choreograph, continue, emil-design-eng, explain-interface, find-animation-opportunities, fix-layout-shift, gestures, improve-animations, interface-review, interrupt-ui, learn-taste, migrate-oxlint-config, mobile-native, pick-ui-library, prototype, remove-animations, review-animations, state-machine, upskill, variant, viewport-audit, write-swift.

Plugins with no recorded skill call: caveman, ponytail (both run as always-on session hooks, so they are used without a skill call), playwright, superdesign, vercel.

Broduction project skills not used: most of `C:\Broduction\.claude\skills` (the SEO set, matt pocock extras such as tdd, triage, to-spec, handoff, and so on).
