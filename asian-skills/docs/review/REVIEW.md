# Skill review

Decisions from the keep/remove grilling on 2026-12-12. Started from 135 ticked skills; 90 remain in 11 sets.
Renames, merges and slash-command changes wait for the next session; they are collected under "Deferred".

**Focus of the pack:** website design, software development, app development, social media content, brand identity.

**Docs home:** planning output goes in the repo's `docs/` folder: `docs/CONTEXT.md`, `docs/adr/`, `docs/research/`, `docs/workflows/`, `docs/specs/`.

## Sets

| Set | Kept | Added | Removed |
|---|---|---|---|
| planning (14) | grilling, grill-me, grill-with-docs, loop-me, write-spec, product-brainstorming, research, deep-research, ask-matt, wayfinder | domain-modeling, to-spec, to-tickets, handoff | sprint-planning, roadmap-update |
| engineering (16) | implement, code-review, thermo-nuclear-code-quality-review, diagnosing-bugs, codebase-design, improve-codebase-architecture, deslop-code, ponytail, create-verification-skill, create-a-backend, auth | tdd, react-best-practices, web-design-guidelines, composition-patterns, supabase-postgres-best-practices | deslop, debug, tech-debt, architecture, system-design, testing-strategy, documentation |
| agents (4) | afk, chief-of-staff, loop-design-check, skill-creator | | swarm, dev-team, team-agent-orchestration, council-multi-model |
| design (14) | impeccable, frontend-design, emil-design-eng, better-interface, better-layout, better-typography, better-colors, better-ui, better-writing, prototype, ui-styling, mobile-native, wireframe-writer, wireframe-reviewer | | emil-prototype, apple-design, superdesign, design, ux-copy, design-handoff, design-system, user-research |
| motion (2) | better-motion, find-animation-opportunities | | animate |
| ui-review (5) | better-accessibility, break-ui, fix-layout-shift | interface-review, webapp-testing | break, accessibility-review, frontend-a11y, design-critique |
| app (8) | | animate-expo, gestures, expo-overview, expo-router, expo-native-ui, eas-update, eas-app-stores, expo-upgrade | |
| seo (14) | seo, seo-content, seo-geo, seo-google, seo-drift, seo-unlighthouse, keyword-research, keyword-clustering, competitor-analysis, competitive-landscape, local-seo | seo-audit (Broduction's one-page version), seo-schema, seo-technical | seo-audit (claude-seo 15-agent version), seo-dataforseo, seo-firecrawl, seo-seranking, seo-backlinks |
| content (7) | social-hook-writer, storytelling-hooks, carousel-narratives, content-creation, canva-creator, watch | titles-and-thumbnails | draft-content |
| marketing (2) | brand (moved from design), marketing-campaign | | brand-review, campaign-plan, competitive-brief, performance-report, ad-manager, content-strategy |
| vercel (4) | deployments-cicd, env-vars, domains, access-protected-vercel-deployment | | knowledge-update, vercel-connect |

**Whole sets removed:** legal-tax (8), sales (4), documents-data (11), browser (3; Claude ships these), broduction (2; they stay in the Broduction repo).

**Not added:** Remotion, canvas-design, theme-factory, brand-guidelines (Anthropic's own brand), the ecc pack.

## Sources of added skills

- expo/skills (`plugins/expo/skills/`): expo-overview, expo-router, expo-native-ui, eas-update, eas-app-stores, expo-upgrade
- vercel-labs/agent-skills: react-best-practices, web-design-guidelines, composition-patterns
- anthropics/skills: webapp-testing
- supabase/agent-skills: supabase-postgres-best-practices
- mattpocock-skills plugin 1.3.1: domain-modeling, tdd, to-spec, to-tickets, handoff
- claude-seo plugin 2.2.4: seo-schema, seo-technical
- `~/.claude/skills`: animate-expo, gestures, interface-review
- claude.ai plugin: titles-and-thumbnails
- `C:\Broduction\.claude\skills`: seo-audit

## Structure and merges session (2026-12-12)

**Decided, round 1**
- The pack is a Claude Code plugin marketplace, like Matt's. A repo's committed `.claude/settings.json` names it and turns on the plugins it needs.
- claude-seo: remove the copies and turn on the upstream claude-seo plugin. Removed seo, seo-content, seo-drift, seo-geo, seo-google, seo-schema, seo-technical, seo-unlighthouse. The five OpenSEO skills and the one-page seo-audit stay as copies.
- Everything else is copied, with `sources.json` recording each skill's original repo and commit.
- caveman and ponytail are not used (2026-12-12). ponytail, the only one ticked, is copied in as `turn-off-the-lights`.
- impeccable's three hooks (session start, after Edit/Write, stop) move into the design plugin.
- `config/` holds `CLAUDE.md` and `RTK.md`; a setup script installs them into `~/.claude` once per machine. Personal settings stay out.
- grilling and grill-me merged into `grill-me`; grill-with-docs stays.
- write-spec removed; to-spec stays.
- research and deep-research both stay.
- prototype stays as Emil's UI-variants version.
- ask-matt renamed `which-skill`.

**Still to fix inside the files:** references to `grilling`, `ask-matt` or `write-spec` in grill-with-docs, loop-me, wayfinder, improve-codebase-architecture and which-skill (SKILL.md and PHASE-BOUNDARIES.md).

**Decided, round 2**
- Four plugins: asian-core (planning, engineering, agents), asian-web (design, motion, ui-review, seo, vercel), asian-app, asian-content (content, marketing). Marketplace `asian-skills`.
- Plugin prefixes keep generic names from clashing; the one-page seo-audit is renamed (now `why-not-number-one`) so it never collides with claude-seo's.
- claude-seo comes from its own marketplace.
- `setup.ps1` sets up a machine once; `/housewarming` sets up each repo.
- The full Vercel plugin stays off; four Vercel skills are copied.
- The repo stays private.

**Decided, rounds 3 and 4**
- Every skill renamed with Asian-parent and household names (no fake-accent spellings); descriptions stay plain English. Final table: [NAMES.md](./NAMES.md).
- New skill `asian-standard` (asian-core): scores work out of 200%, fixes every finding, then improves UI, UX, DX and AX (agent experience) in the touched area plus what it connects to. One `asian-standard:` commit per improvement; asks before big changes; follows ponytail; up to 3 rounds; reviewers as Sonnet subagents, at most 3 at once; grades on the Asian scale.
- flying-slipper stays its own skill; asian-standard calls it.

## Done in the build (2026-12-12)

Every item that was deferred was done in the build: docs paths (`docs/CONTEXT.md`, `docs/research/`, `docs/workflows/`), GitHub-first issue tracker rule, research agents on Sonnet with deep research capped at 3, brainstorming reframed for a solo owner with a handoff to udumb, the router rewritten as ask-auntie, afk pointers fixed, write-spec and its CONNECTORS.md link removed.

Fixed after 1.0.0:
- `setup.ps1` installs rtk's PreToolUse hook (`rtk init -g --hook-only --auto-patch`) and yt-dlp (for tv-for-homework URLs).
- asian-app gained use-what-we-have (expo-ui), family-resemblance (expo-design-system), grocery-run (expo-data-fetching) and practice-at-home (expo-dev-client); first-phone names the rest as living in expo/skills.
- housewarming interviews the user first in an empty repo, then writes README.md, docs/CONTEXT.md, decision records and CLAUDE.md before picking bundles.
- On this machine (2026-12-12): the 24 `~/.claude/skills` folders the pack replaces were moved to `~/.claude/backups/skills-2026-12-12/` (with a copy of the old `settings.json`), the three global impeccable hooks were removed (asian-web carries them), and the mattpocock-skills plugin was disabled. Skills the pack does not carry were left in place.
