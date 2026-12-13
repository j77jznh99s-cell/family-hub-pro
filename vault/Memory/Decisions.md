---
tags: [memory, decisions]
---
# Decisions

Newest first. Record who decided, what was decided, and why. Mark decisions that still need a call as **Pending**.

| Date | Project | Decision | Why | Decided by |
| --- | --- | --- | --- | --- |
| 2026-11-09 | Game Asset Store | First game-asset product is a Roblox Luau systems kit (Daily Streaks Kit, $9.99 test price, Gumroad + itch.io first, Creator Store after a Studio test) | Research brief: the only line where a code-only team can compete; pixel/3D packs are crowded at $1-$6 and need art skills | Owner asked for research-first + first pack; Claude chose from the brief |
| 2026-10-30 | Crypto Signals | Separate project and separate new repo from [[Trading Agent]] (forex/OANDA) — not a pivot of the existing repo | Owner: "Different project, new repo" when asked to reconcile the two | Owner |
| 2026-10-21 | Sproutling Isles | Build all remaining RPG steps (5 cooking, 6 companions/mounts/travel, 7 performance) without stopping for approval; report only when finished | Owner: "Stop asking me for approval and continue the process until it is finished" | Owner |
| 2026-10-21 | Sproutling Isles | No Studio play-tests until the RPG is done; keep building steps in order | Owner: "not trying to do any playtest before it's done" (warned that bugs will pile up) | Owner |
| 2026-10-21 | Sproutling Isles | **Open-world fantasy RPG** (Renaissance style, older dungeon-crawl feel; genre ideas from Elden Ring, Shangri-La Frontier, Delicious in Dungeon, Diablo, nothing copied). Replaces the modern-city direction from earlier the same day | Owner | Owner |
| 2026-10-21 | Sproutling Isles | City rebuilt as a fantasy city (horses/carriages, ships, airships instead of cars/boats/planes) | Owner picked the recommended option | Owner |
| 2026-10-21 | Sproutling Isles | Core loop: dungeon loot crawl AND overworld bosses, built side by side | Owner chose 'both equally' | Owner |
| 2026-10-21 | Sproutling Isles | Combat: real-time action (click to attack, dodge roll, stamina, hotkey abilities, phone buttons) | Owner picked the recommended option | Owner |
| 2026-10-21 | Sproutling Isles | Gardening kept: plots grow RPG ingredients for potions and cooking; Sproutlings become companion pets that fight | Owner picked the recommended option | Owner |
| 2026-10-21 | Sproutling Isles | **Turn Sproutling Isles into a city game**: whole city with boats, planes, pets, shops, weapons, tools and abilities. Gardening plots kept for now as player homes (whether to keep the gardening loop is still open) | Owner chose this over a separate new game or a city district add-on | Owner |
| 2026-10-21 | Sproutling Isles | Combat: cartoon, no blood (blasters, swords, abilities with knockback and respawns) | Fits Roblox's widest age rating | Owner (recommended option) |
| 2026-10-21 | Sproutling Isles | Part budget: big but phone-safe, ~25-40k parts with streaming, not 100k | Owner asked for 100k; 100k would crash phones | Owner (recommended option) |
| 2026-10-21 | Sproutling Isles | Visual upgrade: more vibrant effects, buildings and landscape, using owner's reference screenshots for mood only (original designs) | Owner: "more vibrant effects... more structures, more buildings, more landscape" after a play-test that "looks good" | Owner |
| 2026-10-16 | Workspace | Installed Graphify (code knowledge graph) in the repo, with hooks and a SessionStart installer | Owner ran the install command and said "whatever you need to do to get it done" | Owner |
| 2026-10-08 | Workspace | Declined the standalone VPS-based agent project (from a tutorial video); built a [[Knowledge Graph]] memory layer instead, inside the existing sandbox, no new server/cost | Confirms #21: matches the already-researched recommendation (cost, security, duplicates existing setup); gets the real learning/recall benefit without the VPS/Tailscale/messaging-bridge parts | Owner asked for pros/cons, then chose |
| 2026-10-03 | Starling Heist | Build a brand-new Roblox game from scratch that follows what's popular now (steal-and-collect, weekly drops, Halloween event) and Roblox's current rules; Sproutling Isles is kept as it is, not deleted | Owner: "start from the beginning and build it completely fresh… follows what's popular right now and the rules and regulations that Roblox set" | Owner (Claude chose the concept from the 2026-10-03 market refresh) |
| 2026-10-03 | Starling Heist | No paid random items, no trading, nothing sold for Robux protects from thieves or changes odds | Avoids the paid-random-items odds/PolicyService rules entirely and keeps it fair | Claude (design pillar) |
| 2026-09-27 | Workspace | Paused the "Hourly project work (worker)" Routine (`trig_012vmVxmbAkxxY59wCnKaG1J`) — disabled, not deleted, so it keeps its run history and can be turned back on | Owner: "Pause the hourly queue" | Owner |
| 2026-09-26 | Workspace | Cheapest way that still gets work done: up to 3 tasks per hourly run (~20 min each, since Routines can't fire more than hourly), quick exit when blocked, cheaper models for routine agents, no paid services | Owner: "cheapest way possible", "20 minutes if you can" | Owner asked, Claude chose |
| 2026-09-26 | Workspace | Anything that costs money: never pay; push-notify the owner and list it in [[Work Queue]] | Owner: "notified if anything needs to be paid for beforehand" | Owner |
| 2026-09-26 | Workspace | Hourly workflow 24/7 (fresh cloud session each hour, one task from [[Work Queue]]) + morning summary at ~7:45 am Eastern; new projects allowed (max one a day, owner OKs before real building) | Owner: "continue working on projects, make new projects, summary in the morning" | Owner |
| 2026-09-26 | Workspace | Owner's time zone: US Eastern | For scheduling | Owner |
| 2026-09-26 | Selling | Sell digital products on Gumroad first; print-on-demand later | $0 up front, no stock, StarNet supports it | Owner |
| 2026-09-26 | Selling | **All products must be original** (rule is section 1 of [[Gumroad Digital Products]] and a house rule in `CLAUDE.md`) | Owner: "make all products original" | Owner |
| 2026-09-26 | StarNet | Run lean: medium effort, max 25 steps per task, max 2 agents at once, only 2 scheduled jobs, caching on | Owner: "without overworking it or using more processing power than needed" | Owner asked, Claude chose |
| 2026-09-26 | StarNet | Models per job: Haiku 4.5 for summaries, Sonnet 5 for research, Opus 5 for design (on demand only) | Owner: "pick the most effective for the job"; cheapest model that does each job well | Owner asked, Claude chose |
| 2026-09-26 | StarNet | Cap each run at $1; Night Shift off for the first week | Safety defaults, owner accepted | Owner asked, Claude chose |
| 2026-09-25 | StarNet | Brain = **Anthropic API key** | Best quality; owner's choice | Owner |
| 2026-09-25 | StarNet | Spending cap **$5/day**, paid from the prepaid deposit already in the Anthropic Console (no new money) | Keeps cost fixed to the deposit | Owner |
| 2026-09-23 | Workspace | `main` is the default branch and the home of memory (verified 2026-09-23) | New sessions load `CLAUDE.md` + `vault/` automatically | Owner + Claude |
| 2026-09-23 | Sproutling Isles | Rebirth during a snatch: the thief can still win; a failed carry makes the Sproutling vanish (no dupe, a thief can't block rebirth) | QA M3 fix | Claude (roblox-engineer) |
| 2026-09-23 | Workspace | GitHub is the source of truth for memory; Obsidian is optional (open `vault/` as a vault) | Obsidian isn't synced; GitHub is reachable from phone, laptop and every Claude session | Owner + Claude |
| 2026-09-23 | Sproutling Isles | Build the top-revenue genre: collect/grow/idle sim with a light PvP "snatch" layer | Grow a Garden, Steal a Brainrot and Fish It led 2025–26; the loop fits Roblox's 28-day retention ranking | Owner asked for the top pick; Claude chose |
| 2026-09-23 | Sproutling Isles | Everything original: names, species, currency (Dew), map; only genre conventions are shared | Owner: "completely original, just with similarities" | Owner |
| 2026-09-23 | Sproutling Isles | Monetize time and flair, never power over other players | Keeps snatching fair; Roblox players tend to leave pay-to-win games | Claude (design pillar) |

### Pending owner decisions (answer any time; recommendations in brackets)
**Top priority (blocks the next build)**
| # | Decision | Recommendation |
| --- | --- | --- |
| 22 | Starling Heist vs. Sproutling Isles: launch Starling Heist first, keep both, or shelve Sproutling Isles? | Launch Starling Heist first (it matches today's #1 genre; Sproutling's garden genre is fading), keep Sproutling for later |
| 1 | Snatching: core, or opt-in PvP toggle? | Core, with the shield + gate lock |
| 2 | Launch plan: closed beta 2–8 Oct, public launch Sat 10 Oct? | Yes, if the Studio play-test is clean by about 1 Oct |
| 3 | Game owned by your personal account or a Roblox group? | A group (easier to add collaborators later) |
| 4 | Trading: Dew untradeable? Gifts allowed? 15-min playtime gate? Snatched items trade-locked 10 min? | Yes / yes, with a warning / yes / yes |

**Economy and store**
| # | Decision | Recommendation |
| --- | --- | --- |
| 5 | Repeat Starter Pack purchases: keep granting 5,000 Dew, or refuse? | Keep (the store hides it anyway) |
| 6 | Gate re-lock cooldown? | No cooldown for now; review after beta data |
| 7 | Pond Dew payout: 15–45 s of income (current) or "minutes" of income? | Keep current |
| 8 | Private server price: 50 R$/month or free? | 50 R$ |
| 9 | Regional pricing on? | On |
| 10 | Halloween: Summon Spooky Fog 149 R$; Harvest Bundle 99 R$ | Yes to both |

**Money you would spend**
| # | Decision | Recommendation |
| --- | --- | --- |
| 11 | Art budget (estimate 250–410 h); start with a paid test of 3 species + face sheet? | Yes, start with the test |
| 12 | Test ad budget of $50–100 in weeks 2–3 (only if beta D1 ≥ 30%) | Yes |
| 13 | Paid creator videos at $25–150 each | Later, after organic clips |
| 14 | Rewarded video ads plan + ad-reward products | Yes, once eligible |
| 15 | Gate look: glowing vine curtain instead of a laser? | Yes (fits the art style) |

**2026-10-22 (session call, owner can override):** vehicles stay in the Renaissance theme (carriages for cars, ornithopter for planes, aerial screw for helicopters) because the owner earlier chose a Renaissance fantasy RPG; a modern reskin is possible if the owner wants real cars/planes.

**Selling agents ([[StarNet Automation]])**
| # | Decision | Recommendation |
| --- | --- | --- |
| 20 | Which product line first: family printables, Roblox game-making guides, or spreadsheet/Notion templates? | Family printables (easiest to make well and check for originality) |

~~21 | StarNet: put on hold and stay on the cloud setup? | Yes~~ — **resolved 2026-10-08**: owner
declined a separate VPS-based agent (from a tutorial video) in favor of staying on the current setup
and adding a [[Knowledge Graph]] memory layer instead. See the 2026-10-08 row above. StarNet itself
(the local pixel-art station) remains on hold, unchanged.

- 2026-10-24: Sproutling Isles part budget raised from ~40k to 100k (owner). StreamingEnabled stays on.
- 2026-10-24: The whole world must read as one connected map from the start island to the far coast (owner).
- 2026-10-24: Garden plots live in Greenhollow Gardens (a farm village off the city), not on the garden island (owner). Shop prices stay as they are (owner retracted "open shops free").

## 2026-12-13: Three new trading ideas a day
Owner: "more if possible". The review tests 3 backlog ideas per run (was 1). To limit lucky passes, a new idea must also pass on 1d or an earlier 2-year window.

## 2026-12-13: The trading review tests one new idea every day
Owner: "yes test one new idea a day". Ideas come from the backlog in [[Trading Research Review]]. Still only shown if they pass the backtest gate.

## 2026-12-04: Strategies are backtested before the owner sees them
Owner: "do daily reviews and back test the strategies before showing them to me every time". A daily review runs
in its own section ([[Trading Research Review]]). Only ideas that pass the backtest gate are shown; the bot's live rule is always reported. Research only.

## 2026-12-04: No cracks or piracy tools from repo reels
Claude declined to install software cracks, license bypasses, DLC unlockers, lock-screen crackers and paywall bypasses
(WitherOrNot, TheMythologist/GenP). Repos like these are reviewed and logged in [[Repo Reviews]] but never installed.

## 2026-12-04: Tighten the Bybit risk gate (audit #1, #3, #4)
Owner approved fixing audit findings 1, 3 and 4. Gate now: 3-symbol allow-list, stop/TP side checks, max stop 10% of mark,
1% risk rule (+5% tolerance), one order at a time (in-process + cross-process lock, fail closed), trusted paths from a
root-owned `/etc/risk-gate/gate.env`. Branch `claude/bybit-trading-bot-risk-gate-r7apfr`, commits cab48e2, 70ec213, 75d85b6.

## 2026-12-04: Bybit audit #5 and #9 fixed
Owner approved. Kill switch fails closed (any error reading the halt file = halted). Scripts use a separate read-only key;
only the gate holds the trading key. Telegram `/close` starts the gate the hardened way with a minimal env, and on mainnet
refuses without the hardened setup. Commits 8a85c65, 1ba9502.
