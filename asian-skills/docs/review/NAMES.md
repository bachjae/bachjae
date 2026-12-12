# Skill names

Joke names come from Asian-parent lines and household references. Descriptions stay in plain English so Claude still picks the right skill.
Approved 2026-12-12 and applied.

## asian-core

| Name | Original | What it does |
|---|---|---|
| asian-standard | (new) | Scores finished work out of 200% and keeps improving it past what was asked |
| housewarming | (new, pack-init) | Turns on the right asian-skills plugins for this repo |
| udumb | grill-me | Interviews you relentlessly until a plan holds up |
| udumb-take-notes | grill-with-docs | Same interview, and writes `docs/CONTEXT.md` and decision records as it goes |
| ask-auntie | which-skill | Tells you which skill fits your situation |
| family-tree | domain-modeling | Builds the project's shared terms and records decisions |
| family-meeting | product-brainstorming | Widens the options before you pick one idea |
| go-library | research | One agent reads primary sources and writes findings to `docs/research/` |
| cousin-at-harvard | deep-research | Up to 3 agents research a market question and write a report |
| write-it-down | to-spec | Turns the conversation into a spec issue |
| chore-list | to-tickets | Splits a spec into ordered tickets |
| five-year-plan | wayfinder | Maps work too big for one session as decision tickets |
| daily-routine | loop-me | Interviews you about recurring work and writes workflow specs |
| tell-your-brother | handoff | Writes a handoff so a fresh session can continue |
| do-homework | implement | Builds a spec or ticket test-first, then reviews it |
| no-test-no-dinner | tdd | Test-driven development, one red-green step at a time |
| report-card | code-review | Reviews a diff against repo rules and the issue it came from |
| flying-slipper | thermo-nuclear-code-quality-review | Extremely strict maintainability review |
| who-did-this | diagnosing-bugs | Builds a reliable failing test, then hunts the cause |
| clean-your-room | deslop-code | Removes AI-generated code slop |
| turn-off-the-lights | ponytail | Smallest complete change; nothing wasted |
| house-rules | codebase-design | Vocabulary for designing deep modules |
| renovate | improve-codebase-architecture | Finds refactors that make modules deeper and easier to test |
| show-your-work | create-verification-skill | Generates a skill that drives your app like a user |
| family-business | create-a-backend | Chooses and builds the backend shape |
| stranger-danger | auth | Sets up sign-in (Clerk, Better Auth, Auth0) on Next.js |
| piano-practice | react-best-practices | Vercel's 70 React and Next.js performance rules |
| hand-me-downs | composition-patterns | React component composition patterns |
| family-ledger | supabase-postgres-best-practices | Postgres query, index and schema rules |
| table-manners | web-design-guidelines | Checks UI code against web interface guidelines |
| mom-is-out | afk | Works through the project for hours while you're away |
| eldest-child | chief-of-staff | Pursues one long goal by coordinating subagents |
| stop-going-in-circles | loop-design-check | Designs and reviews an agent loop so it can't spin or cheat |
| extra-classes | skill-creator | Creates and tests new skills |

## asian-web

| Name | Original | What it does |
|---|---|---|
| not-good-enough | impeccable | Full design direction, critique, polish and build |
| look-presentable | frontend-design | Distinctive visual direction for new UI |
| practice-until-perfect | emil-design-eng | Emil Kowalski's design-engineering polish philosophy |
| parent-teacher-conference | better-interface | Runs every design reviewer and returns one ranked report |
| sit-up-straight | better-layout | Grouping, alignment, spacing, responsive structure |
| neat-handwriting | better-typography | Type scale, spacing, wrapping, punctuation |
| matching-clothes | better-colors | Palettes, color tokens, measured contrast |
| iron-your-shirt | better-ui | Radius, shadows, optical alignment, icon states |
| say-thank-you | better-writing | Interface copy: labels, errors, empty states |
| try-every-instrument | prototype | Builds several UI variants behind a picker |
| school-uniform | ui-styling | shadcn/ui and Tailwind reference |
| blend-in | mobile-native | Makes a web app feel installed on a phone |
| seating-chart | wireframe-writer | Plans a page section by section toward one conversion |
| red-pen | wireframe-reviewer | Critiques a page structure |
| walk-dont-run | better-motion | Decides what animates, with exact values |
| join-dance-club | find-animation-opportunities | Finds where the UI should animate, and where it shouldn't |
| think-of-grandma | better-accessibility | Keyboard, screen reader, WCAG 2.2 |
| little-cousin-visits | break-ui | Throws worst-case data at the UI |
| sit-still | fix-layout-shift | Finds and fixes content that jumps while loading |
| inspect-before-guests | interface-review | Reviews a branch for interface regressions |
| mock-exam | webapp-testing | Drives the local app in Playwright and takes screenshots |
| why-not-number-one | seo-audit (seo-report) | One-page plain-language SEO report with one action for the week |
| auntie-gossip | keyword-research | Finds keyword opportunities (OpenSEO) |
| sort-the-tupperware | keyword-clustering | Groups keywords and maps them to pages |
| compare-to-cousin | competitor-analysis | One competitor in depth |
| class-ranking | competitive-landscape | Who's winning the whole search market |
| neighborhood-reputation | local-seo | Google Maps and the local pack |
| first-day-of-school | deployments-cicd | Deploy, promote, roll back on Vercel |
| secret-family-recipe | env-vars | Vercel environment variables |
| home-address | domains | Domains and DNS on Vercel |
| spare-key | access-protected-vercel-deployment | Gets into protected Vercel previews for testing |

## asian-app

| Name | Original | What it does |
|---|---|---|
| first-phone | expo-overview | Expo overview and where to start |
| mom-taxi | expo-router | Navigation with Expo Router |
| phone-manners | expo-native-ui | Native UI patterns in Expo |
| call-your-mother | eas-update | Over-the-air updates with EAS Update |
| college-application | eas-app-stores | Submitting to the App Store and Google Play |
| skip-a-grade | expo-upgrade | Upgrading the Expo SDK |
| talent-show | animate-expo | Animation in React Native and Expo |
| dont-point | gestures | Drag, swipe and sheets that follow the finger |
| use-what-we-have | expo-ui | Native SwiftUI and Jetpack Compose controls through @expo/ui |
| family-resemblance | expo-design-system | Theme, design tokens and component conventions for an Expo app |
| grocery-run | expo-data-fetching | Data fetching in Expo: React Query, caching, offline, loading and error states |
| practice-at-home | expo-dev-client | Development builds for local and internal testing |

## asian-content

| Name | Original | What it does |
|---|---|---|
| family-name | brand | Brand identity, voice, guidelines, tokens |
| red-envelope | marketing-campaign | Plans a launch campaign that converts |
| forward-to-family-chat | social-hook-writer | Hooks for text posts (LinkedIn, X, Threads) |
| back-in-my-day | storytelling-hooks | Hooks and scripts for short-form video |
| photo-album | carousel-narratives | Instagram and LinkedIn carousels |
| holiday-card | content-creation | Marketing copy across channels |
| fridge-display | canva-creator | Runs a campaign through Canva designs and captions |
| brag-to-relatives | titles-and-thumbnails | Video titles and thumbnail ideas |
| tv-for-homework | watch | Watches a video and answers questions about it |
