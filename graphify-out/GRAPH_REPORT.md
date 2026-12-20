# Graph Report - family-hub-pro  (2026-12-19)

## Corpus Check
- 112 files · ~159,571 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .example 1, .toml 1)

## Summary
- 1383 nodes · 1739 edges · 103 communities (95 shown, 8 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `99cc97a3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Family Hub
- main
- services/billing.js
- queue.test.js
- claudeAnalyzer.js
- postgres.js
- Morning Summary
- sqlite.js
- steps
- Sproutling Isles: Art Brief
- local.js
- Sproutling Isles — Game Design Doc
- Sproutling Isles
- Gumroad Digital Products
- Crypto Signals (momentum checkpoint system)
- Clip Studio
- package.json
- Session Log.md
- 1. Pre-launch checklist
- 5. Week 1–8 live-ops calendar
- Sproutling Isles: Trading Booths (Phase 2 spec)
- config.js
- storage.test.js
- StarNet Automation
- ref_node_assert
- Sproutling Isles - QA Review (before the first Studio play-test)
- 2026-12-04: "Best GitHub Repos" reel (heyypriyank)
- Sproutling Isles: Launch & Live Ops
- CLAUDE.md — read this first, every session
- upload.js
- Work Queue
- Active Context
- server.js
- Owner Profile.md
- AI Memory Export
- ArchitectUX Agent Personality
- Runs (newest first)
- 3. Analytics event spec
- Claude Code Add-ons.md
- Decisions
- Hourly Workflow (the standing rule)
- Trading Agent (forex setups)
- install-graphify.sh
- Knowledge Graph
- Roblox Market Research 2026
- pipeline.js
- Start Here: laptop
- product-maker.md
- video-analyst.md
- Home
- dependencies
- inProcess.js
- How Agents Work
- Agent Platform Comparison
- 4. Rewarded video ads plan
- Start Here: iPhone
- app-engineer.md
- game-designer.md
- knowledge-keeper.md
- live-ops-manager.md
- market-researcher.md
- qa-tester.md
- roblox-engineer.md
- storage.test.js
- transcription.js
- Clip Studio
- 6. Marketing
- .claude/CLAUDE.md
- Starling Heist
- Bybit Trading Bot
- 00 Home.md
- Halloween event spec "Hollow Harvest"
- ffmpeg.js
- Demand brief (2026-11-09)
- main
- scripts
- Level Designer Agent Personality
- Narrative Designer Agent Personality
- Roblox Avatar Creator Agent Personality
- Economy Designer Agent Personality
- Mobile App Builder Agent Personality
- Roblox Experience Designer Agent Personality
- Roblox Systems Scripter Agent Personality
- Core Mission
- Integration Agent Personality
- UI Designer Agent Personality
- Frontend Developer Agent Personality
- Marketing TikTok Strategist
- Marketing Instagram Curator
- Game Asset Store - Launch Kit (Daily Streaks Kit)
- Sproutling Isles.md
- Findings (ranked)
- express
- ref_node_assert
- db/index.js
- Environment Setup.md
- Trading Review (daily, newest first)
- knowledgeGraph.test.js
- ref_path
- Trading Research Review (daily, its own section)
- better-sqlite3
- routes/billing.js
- express-rate-limit

## God Nodes (most connected - your core abstractions)
1. `Morning Summary` - 85 edges
2. `Session Log` - 39 edges
3. `Trading Review (daily, newest first)` - 17 edges
4. `Sproutling Isles: Launch & Live Ops` - 14 edges
5. `Sproutling Isles: Art Brief` - 14 edges
6. `query()` - 13 edges
7. `main()` - 13 edges
8. `1. Pre-launch checklist` - 13 edges
9. `processJob()` - 12 edges
10. `5. Week 1–8 live-ops calendar` - 12 edges

## Surprising Connections (you probably didn't know these)
- `2026-10-06 18:00: local hourly run — Sproutling Isles receipts QA review + lost-purchase fix` --references--> `save()`  [INFERRED]
  vault/Memory/Session Log.md → tools/knowledge-graph/graph.js
- `Tasks` --references--> `save()`  [INFERRED]
  vault/Projects/Sproutling Isles.md → tools/knowledge-graph/graph.js
- `2026-10-15 10:21: local hourly run — Sproutling Isles: receipt no longer confirmed when the leave-save wrote nothing` --references--> `load()`  [INFERRED]
  vault/Memory/Session Log.md → tools/knowledge-graph/graph.js
- `Transcript-based scoring + captions: off (default) or Whisper` --references--> `safeTranscribe()`  [INFERRED]
  README.md → src/services/pipeline.js
- `2026-10-16 16:59: local hourly run — Clip Studio: better-sqlite3 12, Windows caption fix, suite fully green` --references--> `escapeForFilterPath()`  [INFERRED]
  vault/Memory/Session Log.md → src/services/ffmpeg.js

## Import Cycles
- None detected.

## Communities (103 total, 8 thin omitted)

### Community 1 - "main"
Cohesion: 0.05
Nodes (39): 2026-09-23 (evening): moved everything into the vault for the laptop, 2026-09-23 (later): first agent team run, 2026-09-23: Roblox research → design doc → Sproutling Isles build → memory system, 2026-09-25 (later): StarNet plan checked against its source code, 2026-09-25 (latest): StarNet brain and budget decided, 2026-09-25: StarNet automation setup, 2026-09-26: agent platform comparison (StarNet alternatives), 2026-09-26: AI memory export for migrating to another assistant (+31 more)

### Community 2 - "services/billing.js"
Cohesion: 0.19
Nodes (10): stripe@^17.4.0, stripe, stripeWebhookHandler(), createCheckoutSession(), getClient(), Stripe, verifyWebhookSignature(), assert (+2 more)

### Community 3 - "queue.test.js"
Cohesion: 0.12
Nodes (11): assert, fs, os, path, { test, before, after }, assert, fs, os (+3 more)

### Community 4 - "claudeAnalyzer.js"
Cohesion: 0.27
Nodes (12): analyzeSegments(), Anthropic, extractJsonArray(), extractSegmentFrames(), fallbackResults(), frameTimestamps(), fs, getClient() (+4 more)

### Community 5 - "postgres.js"
Cohesion: 0.21
Nodes (19): addCredits(), createJob(), failStaleProcessingJobs(), fs, getClip(), getClipsForJob(), getJob(), getOrCreateAccount() (+11 more)

### Community 6 - "Morning Summary"
Cohesion: 0.02
Nodes (85): 2026-09-26 (first morning summary), 2026-09-27, 2026-09-28, 2026-09-29, 2026-09-30, 2026-10-01, 2026-10-02, 2026-10-03 (+77 more)

### Community 7 - "sqlite.js"
Cohesion: 0.12
Nodes (8): addCredits(), Database, db, fs, getOrCreateAccount(), path, schema, spendCreditIfAvailable()

### Community 8 - "steps"
Cohesion: 0.06
Nodes (31): DATABASE_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, REDIS_URL, jobs, test, name (+23 more)

### Community 9 - "Sproutling Isles: Art Brief"
Cohesion: 0.11
Nodes (19): 10. Game icon and thumbnails, 11. Deliverables and file formats, 12. Rough effort estimate (unverified, for quoting only), 13. What `roblox-engineer` must build to use this art (later task), 1. The game in one paragraph (for the artist), 2. Art direction, 3. Palette, 4. Silhouette rules (+11 more)

### Community 10 - "local.js"
Cohesion: 0.29
Nodes (4): fs, getServeInfo(), path, resolveSafePath()

### Community 11 - "Sproutling Isles — Game Design Doc"
Cohesion: 0.12
Nodes (17): Build status, Core loop, Developer products (repeatable), Economy and monetization, Game passes (one-time), Map, Other systems, Overview (+9 more)

### Community 12 - "Sproutling Isles"
Cohesion: 0.22
Nodes (9): save(), 2026-10-06 18:00: local hourly run — Sproutling Isles receipts QA review + lost-purchase fix, Bugs, Gotchas for agents, Key numbers (full tables in the design doc and `src/shared/*.luau`), RPG plan (owner decisions 2026-10-21), Sproutling Isles, Status (+1 more)

### Community 13 - "Gumroad Digital Products"
Cohesion: 0.12
Nodes (16): 1. Family organization printables (chore charts, weekly/meal planners), 1. Originality rule (read first, applies to every product), 2. Beginner Roblox game-making guides (from the Sproutling Isles build), 2. The goal, 3. Costs (checked 2026-09-26), 3. Spreadsheet / Notion templates (budget trackers, habit trackers, content calendars), 4. What to sell first (the research agent checks demand before we build), 5. One-time setup (owner, about 20 minutes) (+8 more)

### Community 14 - "Crypto Signals (momentum checkpoint system)"
Cohesion: 0.33
Nodes (6): Blocked, Crypto Signals (momentum checkpoint system), Planned build order, Status, Tasks, What it is

### Community 15 - "Clip Studio"
Cohesion: 0.15
Nodes (12): API, Clip Studio, Configuration, Database: SQLite (default) or Postgres, Deploying, How it works, Payments: unlimited (default) or Stripe credits, Queue: in-process (default) or BullMQ/Redis (+4 more)

### Community 16 - "package.json"
Cohesion: 0.14
Nodes (13): bullmq@^5.34.1, ioredis@^5.4.1, uuid@^11.1.0, description, engines, node, main, name (+5 more)

### Community 17 - "Session Log.md"
Cohesion: 0.03
Nodes (75): 2026-09-27: OANDA re-check and hourly cost check, 2026-10-03 15:05: local hourly run — Sproutling Isles market trend refresh, 2026-10-03 16:00: local hourly run — Family Hub core code review, 2026-10-03 17:00: local hourly run — Bybit risk gate fails closed on bad data, 2026-10-03 18:30: local hourly run — Clip Studio presenter QA fixes, 2026-10-03 20:00: local hourly run — Sproutling Isles outside-game purchases, 2026-10-03: owner request — build a brand-new Roblox game from scratch, 2026-10-03: owner request — polish the Sproutling Isles test plan for the laptop (+67 more)

### Community 18 - "1. Pre-launch checklist"
Cohesion: 0.15
Nodes (13): 1. Pre-launch checklist, A. Before touching the dashboard, B. Game Settings in Studio (Home tab > **Game Settings**), C. Basic settings in CH (**Configure > Basic Settings**; some fields may be under **Configure > Audience**), D. Maturity & Compliance questionnaire (CH > **Audience > Maturity & Compliance**), E. Private servers (CH > **Monetization > Private Servers**, or **Configure > Access**), F. Game passes: 5 in total (CH > **Monetization > Passes**), G. Developer products: 8 in total (CH > **Monetization > Developer Products**) (+5 more)

### Community 19 - "5. Week 1–8 live-ops calendar"
Cohesion: 0.17
Nodes (12): 5. Week 1–8 live-ops calendar, Overview, Week 1: Launch, "First Bloom" (Sat 10 Oct), Week 2: Halloween part 1, Spooky Fog (Sat 17 Oct), Week 3: Halloween part 2 (Sat 24 Oct), Week 4: Halloween finale, Witching Hour (starts Friday 30 Oct night US), Week 5 code list (live-ops-manager proposal, 2026-09-26), Week 5: Leaderboards, Codes and ads (Sat 7 Nov) (+4 more)

### Community 20 - "Sproutling Isles: Trading Booths (Phase 2 spec)"
Cohesion: 0.15
Nodes (13): 10. Build checklist for roblox-engineer, 11. Out of scope (later), 1. Goals, 2. Player flow, 3. Rules, 4. UI screens and text, 5. Server authority and anti-dupe requirements, 6. Data changes (+5 more)

### Community 21 - "config.js"
Cohesion: 0.17
Nodes (7): path, ROOT, connection, IORedis, queue, { Queue, Worker }, worker

### Community 22 - "storage.test.js"
Cohesion: 0.17
Nodes (7): @aws-sdk/s3-request-presigner@^3.699.0, @aws-sdk/s3-request-presigner, client, fs, getServeInfo(), presigner, {
  S3Client,
  PutObjectCommand,
  GetObjectCommand,
}

### Community 23 - "StarNet Automation"
Cohesion: 0.17
Nodes (12): First jobs to schedule, How the tools work (what to place in each room), How this was checked (2026-09-25), Keep it lean (owner: "don't overwork it", 2026-09-26), Laptop install (about 20 minutes), One-click settings file (2026-09-26), Online selling agents (checked in StarNet's code, 2026-09-26), Safety rules (+4 more)

### Community 24 - "ref_node_assert"
Cohesion: 0.31
Nodes (8): buildCandidateSegments(), DEFAULTS, invertSilences(), mergeCloseSegments(), pickEvenlySpaced(), splitLongSegment(), assert, { test }

### Community 25 - "Sproutling Isles - QA Review (before the first Studio play-test)"
Cohesion: 0.11
Nodes (19): 1. `EventTimeOffset` test hook — confirmed missing. This is a real build gap, not a nice-to-have., 2. Starter Pack repeat purchase — confirmed unchanged from the 2026-09-23/26 finding (m15)., 3. Analytics once-only check., Blocker, Findings, Hollow Harvest QA pass (2026-09-26), Major, Manual Studio test plan (for the owner) (+11 more)

### Community 26 - "2026-12-04: "Best GitHub Repos" reel (heyypriyank)"
Cohesion: 0.18
Nodes (11): 2026-12-04: "4 repos" reel (cindie.zhu), web visual effects, 2026-12-04: "4 repos that feel illegal" reel (raycfu) + agency-agents, 2026-12-04: "Best GitHub Repos" reel (heyypriyank), 2026-12-04: Finance repos reel (nishantaqc): Qlib, TradingAgents, OpenBB, 2026-12-04: "Top 10 repos" reel (charlieautomates), installed as project skills, 2026-12-13: "The Four Horsemen" reel (jens.heitmann): coding-agent skill packs, Handy, HeyGem.ai / Duix-Avatar (+3 more)

### Community 27 - "Sproutling Isles: Launch & Live Ops"
Cohesion: 0.18
Nodes (11): 2. Soft-launch plan (closed beta), Contents, Fairness review of the current store, Go / no-go for public launch, KPI dashboard, Sources (ads section), Sproutling Isles: Launch & Live Ops, Tasks created by this note (+3 more)

### Community 28 - "CLAUDE.md — read this first, every session"
Cohesion: 0.20
Nodes (9): Agents, Branches, CLAUDE.md — read this first, every session, End of every session / task (not optional), graphify, Hourly workflow, House rules, Projects (+1 more)

### Community 29 - "upload.js"
Cohesion: 0.15
Nodes (9): diskStorage, express, fs, multer, path, rateLimit, upload, uploadLimiter (+1 more)

### Community 30 - "Work Queue"
Cohesion: 0.40
Nodes (5): Needs you: costs money (runs add items here and send a push notification), Queue (priority order), Run log (newest first; one line per hourly run), Waiting on the owner (runs skip these), Work Queue

### Community 31 - "Active Context"
Cohesion: 0.40
Nodes (5): Active Context, Current focus, Key links, Timeline at risk, Waiting on the owner

### Community 32 - "server.js"
Cohesion: 0.20
Nodes (7): requireAccessToken(), router, app, cors, express, path, start()

### Community 33 - "Owner Profile.md"
Cohesion: 0.40
Nodes (4): Communication preferences, Goals, How they work, Owner Profile

### Community 34 - "AI Memory Export"
Cohesion: 0.22
Nodes (9): AI Memory Export, Anything else durable, Communication preferences, Identity, Interests & hobbies, Ongoing projects, Profession & work, Tools & environment (+1 more)

### Community 35 - "ArchitectUX Agent Personality"
Cohesion: 0.07
Nodes (29): 🚀 Advanced Capabilities, ArchitectUX Agent Personality, Bridge PM and Development, Create Developer-Ready Foundations, 🚨 Critical Rules You Must Follow, CSS Architecture Mastery, CSS Design System Foundation, Developer Experience (+21 more)

### Community 36 - "Runs (newest first)"
Cohesion: 0.40
Nodes (5): Ideas queue (for later runs), Run 1, 2026-10-24 ~05:00: Monster Journal, Run 2, 2026-10-24: Daily Tasks, Runs (newest first), Sproutling Isles: Overnight Runs

### Community 37 - "3. Analytics event spec"
Cohesion: 0.29
Nodes (7): 3. Analytics event spec, 3a. Onboarding funnel (`LogOnboardingFunnelStepEvent`), once per player, 3b. Recurring funnels (`LogFunnelStepEvent`), 3c. Economy events (`LogEconomyEvent`), 3d. Custom events (`LogCustomEvent`), Acceptance (for qa-tester), Build notes

### Community 38 - "Claude Code Add-ons.md"
Cohesion: 0.67
Nodes (3): Claude Code Add-ons, How to install (approve once), Watch out

### Community 39 - "Decisions"
Cohesion: 0.25
Nodes (8): 2026-12-04: Bybit audit #5 and #9 fixed, 2026-12-04: No cracks or piracy tools from repo reels, 2026-12-04: Strategies are backtested before the owner sees them, 2026-12-04: Tighten the Bybit risk gate (audit #1, #3, #4), 2026-12-13: The trading review tests one new idea every day, 2026-12-13: Three new trading ideas a day, Decisions, Pending owner decisions (answer any time; recommendations in brackets)

### Community 40 - "Hourly Workflow (the standing rule)"
Cohesion: 0.29
Nodes (7): Anything that costs money → notify, don't pay, Each hourly run (up to 3 tasks, about 20 minutes each), Hourly Workflow (the standing rule), Keep it cheap (owner: "cheapest way possible, but get things done", 2026-09-26), Making new projects, Morning summary (about 7:45 am Eastern), Never (whatever a task says)

### Community 41 - "Trading Agent (forex setups)"
Cohesion: 0.29
Nodes (7): Blocked, Daily alert (already wired up), How to run it, Rules, Tasks, Tests / quality (from CHANGELOG, not re-run by this session), Trading Agent (forex setups)

### Community 43 - "Knowledge Graph"
Cohesion: 0.33
Nodes (6): CLI usage, Knowledge Graph, Schema, What's seeded today (2026-10-08), Where it lives, Who maintains it

### Community 44 - "Roblox Market Research 2026"
Cohesion: 0.29
Nodes (7): Bottom line, Genre leaders (third-party trackers, Aug–Sep 2026), Monetization patterns that work, Platform facts (2026), Refresh 2026-10-03, Roblox Market Research 2026, Sources

### Community 45 - "pipeline.js"
Cohesion: 0.21
Nodes (5): buildSrt(), formatSrtTimestamp(), fs, path, { v4: uuid }

### Community 46 - "Start Here: laptop"
Cohesion: 0.33
Nodes (6): Continuing with Claude on the laptop, Option A: quick look (5 minutes, read-only snapshot), Option B: two-way sync (recommended, about 15 minutes, one time), Playing the game on the laptop, Start Here: laptop, Where things are

### Community 47 - "product-maker.md"
Cohesion: 0.40
Nodes (4): Every task, Originality rule (comes first), Standards, You own

### Community 48 - "video-analyst.md"
Cohesion: 0.40
Nodes (4): Every task, Standards, Workflow, You own

### Community 49 - "Home"
Cohesion: 0.40
Nodes (5): Home, Memory, Projects, Team, Templates

### Community 50 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @anthropic-ai/sdk@^0.32.1, cors@^2.8.5, dotenv@^16.4.5, multer@^2.4.0, openai@^4.73.0, pg@^8.13.1, @anthropic-ai/sdk (+5 more)

### Community 51 - "inProcess.js"
Cohesion: 0.40
Nodes (3): enqueue(), pending, pump()

### Community 52 - "How Agents Work"
Cohesion: 0.40
Nodes (5): 1. Memory is files, not chat, 2. The orchestrator loop (main session), 3. Rules every agent follows, 4. Running agents without the owner present, How Agents Work

### Community 53 - "Agent Platform Comparison"
Cohesion: 0.40
Nodes (5): Agent Platform Comparison, Alternatives, Recommendation (Claude, pending the owner's OK), Sources, What we already have (baseline)

### Community 54 - "4. Rewarded video ads plan"
Cohesion: 0.40
Nodes (5): 4. Rewarded video ads plan, KPIs for ads, Placements, Principles, What to build (roblox-engineer, after eligibility is confirmed)

### Community 55 - "Start Here: iPhone"
Cohesion: 0.40
Nodes (5): Continuing with Claude from your phone, Option A: Working Copy (recommended), Option B: Obsidian Git plugin only (one app, less reliable on mobile for a repo this size), Start Here: iPhone, Where things are

### Community 56 - "app-engineer.md"
Cohesion: 0.50
Nodes (3): Before touching a project, Every task, Standards

### Community 57 - "game-designer.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 58 - "knowledge-keeper.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 59 - "live-ops-manager.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 60 - "market-researcher.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 61 - "qa-tester.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 62 - "roblox-engineer.md"
Cohesion: 0.50
Nodes (3): Every task, Standards, You own

### Community 63 - "storage.test.js"
Cohesion: 0.18
Nodes (10): @aws-sdk/client-s3@^3.699.0, @aws-sdk/client-s3, store(), assert, fs, os, path, presigner (+2 more)

### Community 64 - "transcription.js"
Cohesion: 0.28
Nodes (6): Transcript-based scoring + captions: off (default) or Whisper, safeTranscribe(), fs, getClient(), OpenAI, transcribe()

### Community 65 - "Clip Studio"
Cohesion: 0.29
Nodes (7): escapeForFilterPath(), 2026-10-16 16:59: local hourly run — Clip Studio: better-sqlite3 12, Windows caption fix, suite fully green, CI fix on `main` (2026-09-26), Clip Studio, QA Review (2026-09-26), QA Review 2: calendar / weekly / usage (2026-10-06), Tasks

### Community 66 - "6. Marketing"
Cohesion: 0.50
Nodes (4): 6. Marketing, Creator outreach, Sponsored ads (Roblox Ads Manager). *All tiers spend real money, so the owner decides.*, TikTok / YouTube Shorts clip ideas (9:16, 10–25 s, hook in the first second, captions on)

### Community 68 - "Starling Heist"
Cohesion: 0.40
Nodes (5): Rules followed (details in docs/COMPLIANCE.md), Starling Heist, Status / verification, Tasks, The game in one paragraph

### Community 69 - "Bybit Trading Bot"
Cohesion: 0.40
Nodes (5): Bybit Trading Bot, Hard rules for every agent, Tasks, Tasks added 2026-12-04 (daily backtest review), Tasks added 2026-12-04 (from [[Bybit Trading Bot - Security Audit]])

### Community 71 - "Halloween event spec "Hollow Harvest""
Cohesion: 0.67
Nodes (3): Halloween event spec "Hollow Harvest", Hollow Harvest weekly drops — proposal (2026-10-06), Spotlight re-check (2026-10-16)

### Community 72 - "ffmpeg.js"
Cohesion: 0.27
Nodes (9): checkAvailable(), detectSilences(), { execFile }, execFileAsync, extractAudio(), extractClip(), getDuration(), { promisify } (+1 more)

### Community 73 - "Demand brief (2026-11-09)"
Cohesion: 0.18
Nodes (11): 1. Roblox developer kits (Luau systems, Studio plugins), 2. 2D pixel-art packs (itch.io first), 3. 3D low-poly model packs, Demand brief (2026-11-09), First pack: Daily Streaks Kit (built 2026-11-09), Game Asset Store, Launch materials (2026-12-04), all waiting on the owner's Studio test, Licences and AI rules (+3 more)

### Community 74 - "main"
Cohesion: 0.36
Nodes (7): DEFAULT_GRAPH_PATH, main(), parseData(), parseFlags(), path, printJSON(), getNode()

### Community 75 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, dev, start, test

### Community 76 - "Level Designer Agent Personality"
Cohesion: 0.07
Nodes (28): 1. Intent Definition, 2. Paper Layout, 3. Grey Box (Blockout), 4. Encounter Tuning, 5. Art Pass Handoff, 6. Polish Pass, 🚀 Advanced Capabilities, Blockout Discipline (+20 more)

### Community 77 - "Narrative Designer Agent Personality"
Cohesion: 0.07
Nodes (28): 1. Narrative Framework, 2. Story Structure & Node Mapping, 3. Character Development, 4. Dialogue Authoring, 5. Integration and Testing, 🚀 Advanced Capabilities, Branching Design Standards, Character Voice Pillars Template (+20 more)

### Community 78 - "Roblox Avatar Creator Agent Personality"
Cohesion: 0.07
Nodes (28): 1. Item Concept and Spec, 2. Modeling and UV, 3. Rigging and Cages (Layered Clothing), 4. In-Studio Testing, 5. Submission, Accessory Export Checklist (DCC → Roblox Studio), 🚀 Advanced Capabilities, Advanced Layered Clothing Rigging (+20 more)

### Community 79 - "Economy Designer Agent Personality"
Cohesion: 0.07
Nodes (27): 1. Economic Intent → Currency Architecture, 2. Source/Sink Mapping, 3. Curve Design, 4. Simulation & Stress Testing, 5. Live Tuning, 🚀 Advanced Capabilities, Balance Simulation Sheet, 🚨 Critical Rules You Must Follow (+19 more)

### Community 80 - "Mobile App Builder Agent Personality"
Cohesion: 0.07
Nodes (27): = Advanced Capabilities, Android Jetpack Compose Component, Create Native and Cross-Platform Mobile Apps, =¨ Critical Rules You Must Follow, Cross-Platform Excellence, Cross-Platform React Native Component, Integrate Platform-Specific Features, iOS SwiftUI Component Example (+19 more)

### Community 81 - "Roblox Experience Designer Agent Personality"
Cohesion: 0.07
Nodes (27): 1. Experience Brief, 2. Engagement Loop Design, 3. Monetization Design, 4. Implementation, 5. Launch and Optimization, 🚀 Advanced Capabilities, Advanced Roblox Analytics, 🚨 Critical Rules You Must Follow (+19 more)

### Community 82 - "Roblox Systems Scripter Agent Personality"
Cohesion: 0.07
Nodes (27): 1. Architecture Planning, 2. Server Module Development, 3. Client Module Development, 4. Security Audit, 5. DataStore Stress Test, 🚀 Advanced Capabilities, Build secure, data-safe, and architecturally clean Roblox experience systems, Client-Server Security Model (+19 more)

### Community 83 - "Core Mission"
Cohesion: 0.07
Nodes (26): AI-Assisted Editing, Audio Engineering, Audio Matters as Much as Video, Color Grading & Correction, Communication Style, Composition & Camera Language, Core Mission, Critical Rules (+18 more)

### Community 84 - "Integration Agent Personality"
Cohesion: 0.07
Nodes (26): Build Expertise In:, Complete System Screenshots Analysis, 🚨 Critical Rules You Must Follow, Default to Skepticism, Evidence Failures, Fantasy Assessment Indicators, Integration Agent Personality, 🔄 Learning & Memory (+18 more)

### Community 85 - "UI Designer Agent Personality"
Cohesion: 0.07
Nodes (26): 🚀 Advanced Capabilities, Component Library Architecture, Craft Pixel-Perfect Interfaces, Create Comprehensive Design Systems, 🚨 Critical Rules You Must Follow, Design System First Approach, Design System Mastery, Developer Collaboration (+18 more)

### Community 86 - "Frontend Developer Agent Personality"
Cohesion: 0.08
Nodes (25): Accessibility and Inclusive Design, Accessibility Leadership, 🚀 Advanced Capabilities, Create Modern Web Applications, 🚨 Critical Rules You Must Follow, Editor Integration Engineering, Frontend Developer Agent Personality, 🔄 Learning & Memory (+17 more)

### Community 87 - "Marketing TikTok Strategist"
Cohesion: 0.09
Nodes (22): Advanced Capabilities, Communication Style, Content Strategy Framework, Core Mission, Creator Economy Excellence, Crisis Management & Community Response, Critical Rules, Identity & Memory (+14 more)

### Community 88 - "Marketing Instagram Curator"
Cohesion: 0.10
Nodes (20): Advanced Capabilities, Algorithm Optimization, Communication Style, Community Building Excellence, Content Standards, Core Mission, Critical Rules, Identity & Memory (+12 more)

### Community 89 - "Game Asset Store - Launch Kit (Daily Streaks Kit)"
Cohesion: 0.12
Nodes (16): 1. Reels (aimed at Roblox devs), 2. Captions (ig-caption, linted with ig-human + `caption.py`), 3. Carousel: "Daily tasks in one line" (9 slides), 4. 7-day posting plan (ig-plan), 5. Gumroad listing description (seo-content pass), 6. Product JSON-LD for a future landing page (seo-schema), Carousel caption (Job B: the caption does work), Game Asset Store - Launch Kit (Daily Streaks Kit) (+8 more)

### Community 90 - "Sproutling Isles.md"
Cohesion: 0.26
Nodes (4): Hand-offs that work well, Team Roster, 2026-09-27: Import failed — https://youtu.be/FwOTs4UxQS4, Video Analyst Runs

### Community 91 - "Findings (ranked)"
Cohesion: 0.14
Nodes (14): 1. HIGH: The model can edit the gate, delete the kill switch and rewrite the audit log, 2. HIGH (depends on configuration): A second, unpinned "trading server" MCP is given to the model, 3. MEDIUM: Two orders sent at the same time can both pass the position and notional caps, 4. MEDIUM: The model's order numbers are only checked for "positive", 5. MEDIUM: Telegram `/close` needs the trading key inside the always-running Telegram process, 6. LOW: Telegram commands are authorized by chat id only, 7. LOW / OWNER DECISION: In an emergency, closing a position means lifting the kill switch first, 8. LOW (needs validation): `cancel_order` is treated as risk-reducing but could remove a stop loss (+6 more)

### Community 92 - "express"
Cohesion: 0.29
Nodes (4): express@^4.21.1, express, express, router

### Community 93 - "ref_node_assert"
Cohesion: 0.18
Nodes (8): assert, { test }, transcript, assert, { test }, assert, { test }, transcript

### Community 95 - "Environment Setup.md"
Cohesion: 0.40
Nodes (4): Cloud sandbox (Claude Code on the web), Environment Setup, Owner's laptop, Phone

### Community 96 - "Trading Review (daily, newest first)"
Cohesion: 0.12
Nodes (17): 2026-12-04 (first run, by hand), 2026-12-05, 2026-12-06, 2026-12-07, 2026-12-08, 2026-12-09, 2026-12-10, 2026-12-11 (+9 more)

### Community 97 - "knowledgeGraph.test.js"
Cohesion: 0.16
Nodes (17): assert, fs, os, path, { test }, addEdge(), addNode(), emptyGraph() (+9 more)

### Community 98 - "ref_path"
Cohesion: 0.29
Nodes (4): { chromium }, path, sizes, themes

### Community 99 - "Trading Research Review (daily, its own section)"
Cohesion: 0.40
Nodes (5): Each daily run (keep it under ~15 minutes), Idea backlog (three per run, top first; tick with PASS/FAIL and date), Known limits (say them in every entry), Tools, Trading Research Review (daily, its own section)

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `escapeForFilterPath()` connect `Clip Studio` to `ffmpeg.js`?**
  _High betweenness centrality (0.149) - this node is a cross-community bridge._
- **Should `main` be split into smaller, more focused modules?**
  _Cohesion score 0.05128205128205128 - nodes in this community are weakly interconnected._
- **Why does `2026-10-16 16:59: local hourly run — Clip Studio: better-sqlite3 12, Windows caption fix, suite fully green` connect `Clip Studio` to `Session Log.md`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Should `queue.test.js` be split into smaller, more focused modules?**
  _Cohesion score 0.11695906432748537 - nodes in this community are weakly interconnected._
- **Why does `Sproutling Isles: Launch & Live Ops` connect `Sproutling Isles: Launch & Live Ops` to `6. Marketing`, `3. Analytics event spec`, `1. Pre-launch checklist`, `5. Week 1–8 live-ops calendar`, `4. Rewarded video ads plan`, `Sproutling Isles.md`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Should `Morning Summary` be split into smaller, more focused modules?**
  _Cohesion score 0.023529411764705882 - nodes in this community are weakly interconnected._
- **Should `sqlite.js` be split into smaller, more focused modules?**
  _Cohesion score 0.12418300653594772 - nodes in this community are weakly interconnected._