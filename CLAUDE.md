# CLAUDE.md — read this first, every session

This repo is the owner's **workspace and long-term memory**. Several projects live here, and
`vault/` is a shared knowledge base (an Obsidian-compatible folder of Markdown notes) that
carries context between sessions, devices (phone and laptop) and agents.

## Start of every session (do this before anything else)

1. Read `vault/00 Home.md` (the index).
2. Read `vault/Memory/Active Context.md` for what's in flight and what the owner wants next.
3. Open the relevant project note in `vault/Projects/` and its **Tasks** list.
4. If you're a subagent, read your own role card in `vault/Agents/Team Roster.md`.

Don't ask the owner to repeat context that is already in the vault.

## End of every session / task (not optional)

Before you finish, update memory so the next session can pick up where you left off:

1. Add a dated entry at the **top** of `vault/Memory/Session Log.md` (template: `vault/Templates/Session Log Entry.md`).
2. Update the project's task list: tick done items, add new ones with an owner role.
3. Record any decision the owner made in `vault/Memory/Decisions.md`.
4. Rewrite `vault/Memory/Active Context.md` so it's true *now* (keep it under ~40 lines).
5. Commit and push. **Memory's home is the `main` branch** (the default branch, so every new session
   loads it). If you worked on a project branch, also copy your `vault/` changes onto `main` and push
   (for example with `git worktree add ../main-wt main`, copy the files, commit, push).

## Projects

| Project | Where the code lives (branch → folder) | Vault note |
| --- | --- | --- |
| Starling Heist (Roblox game) | `claude/starling-heist` → `roblox/starling-heist/` | `vault/Projects/Starling Heist.md` |
| Sproutling Isles (Roblox game) | `claude/roblox-popular-game-trends-6u7sie` → `roblox/sproutling-isles/` | `vault/Projects/Sproutling Isles.md` |
| Clip Studio (AI video clipper) | `claude/video-clip-detection-mvp-g18ggk` → repo root (`src/`); newest work on `claude/hourly-project-processing-ejbqs4` | `vault/Projects/Clip Studio.md` |
| Family Hub (iPhone app + widgets) | `claude/family-hub-widget-1w7cv9` → `FamilyHub/` | `vault/Projects/Family Hub.md` |
| Bybit trading bot (risk-gated) | `claude/bybit-trading-bot-risk-gate-r7apfr` → repo root | `vault/Projects/Bybit Trading Bot.md` |
| Gumroad digital products (selling agents) | No code; run by StarNet agents | `vault/Projects/Gumroad Digital Products.md` |
| Game Asset Store (Roblox kits for sale) | `claude/elegant-carson-k0ja0u` → `products/game-assets/` | `vault/Projects/Game Asset Store.md` |
| Trading Agent (forex setups, review only) | separate repo `j77jznh99s-cell/trading-agent`, branch `claude/hourly-project-processing-ejbqs4` | `vault/Projects/Trading Agent.md` |

## Branches

- `main`: default branch and home of `CLAUDE.md`, `vault/` and `.claude/agents/`. It also carries the Clip Studio code (it was created from that branch).
- Project work happens on the project branches in the table above. Start new projects on a new branch from `main`.

## Hourly workflow

A cloud Routine runs every hour and follows `vault/Playbooks/Hourly Workflow.md` (one task from
`vault/Memory/Work Queue.md` per run). A morning Routine writes `vault/Memory/Morning Summary.md`.

## Agents

Specialist subagents are defined in `.claude/agents/` (one per job title). The main session acts
as **orchestrator**: it picks the right agent, gives it a precise brief (including which vault notes
to read), then checks the result and writes memory. See `vault/Playbooks/How Agents Work.md`.

## House rules

- The owner often works from a phone. Keep chat replies short and put detail in the vault or a doc.
- Games must be **original**: borrow genre conventions, never names, art or code from other games.
- Products for sale must be **original**: made from scratch, no copied or resold content, no other people's brands or characters. See section 1 of `vault/Projects/Gumroad Digital Products.md`.
- Never commit secrets (`.env`, API keys, Roblox cookies). Use `.env.example` for placeholders.
- Trading bot: never weaken or bypass the risk gate, and never place live orders without the owner's explicit go-ahead.
- Code work follows the `karpathy-guidelines` skill: state assumptions, simplest change that works, touch only what the task needs, prove it with a test. For bugs use `diagnosing-bugs`; for new logic, `tdd`.
- Flag anything you could not verify (for example, Roblox code not play-tested in Studio).

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
