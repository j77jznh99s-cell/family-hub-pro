---
tags: [research, repos]
updated: 2026-12-04
---
# Repo Reviews (from videos)

Repos the owner spotted in short videos, checked with the `github-repo-from-video` skill.
Numbers were read off the GitHub pages on 2026-12-04, not taken from the video.

## 2026-12-04: "Best GitHub Repos" reel (heyypriyank)

| Repo | What it is | Stars / open issues | License | Needs | Verdict |
| --- | --- | --- | --- | --- | --- |
| `cjpais/Handy` | Free offline speech-to-text: press a shortcut, talk, text is typed into any app | 41.3k / 61 | MIT (name and logo are not) | Windows, Mac or Linux; GPU optional | **Set up now** (PC) |
| `k2-fsa/OmniVoice` | Text-to-speech in 600+ languages, voice cloning from a 3–10 s clip, voice design | 17.7k / 50 | Apache-2.0 (paid work OK) | Python + GPU locally; free HuggingFace Space works from a phone | **Try in the browser**, install only if needed |
| `suifeng9203/HeyGem.ai` (fork of `duixcom/Duix-Avatar`) | Offline AI avatar: clone a face + voice from video, make lip-synced talking videos | fork 250; upstream 16.5k / 411 | Upstream: free unless >100k users or >$10M revenue | NVIDIA GPU (RTX 4070 advised), 32 GB RAM, Docker + WSL, ~130 GB disk, ~70 GB download | **Skip** |

### Handy
- Replaces paid dictation apps (Wispr Flow, SuperWhisper). Audio stays on the computer.
- Useful for talking to Claude Code on the PC instead of typing.
- Desktop only: no iPhone version (the iPhone keyboard mic already does this).
- Install: download from handy.computer or the GitHub Releases page → run installer → allow
  Microphone (and Accessibility on Mac) → pick a shortcut in Settings. The model downloads by
  itself. Parakeet V3 is the CPU-friendly model; pick it if there's no NVIDIA GPU.

### OmniVoice
- Real and well maintained (k2-fsa is the team behind the Kaldi/Sherpa speech tools).
- Use: voiceovers for Clip Studio / Gumroad / game trailers in a *designed* voice or the owner's own voice.
- Catch: local install needs Python and a GPU. Higgsfield and Descript already do voice for him,
  so this only wins if he wants free, unlimited, or non-English voice.
- README forbids unauthorized cloning. Only clone voices with the speaker's consent.
- Try: huggingface.co/spaces/k2-fsa/OmniVoice (works on iPhone Safari).

### HeyGem.ai / Duix-Avatar
- The reel shows a **fork**, not the original. The fork is a rebranded copy of Duix-Avatar with a
  different contact email, links to a third org, and a paid "co-creation" promo. Use the upstream if ever.
- "Free HeyGen" is half true: it is free, but needs a gaming-class NVIDIA PC, Docker, and ~130 GB.
  411 open issues suggests a rough setup.
- No consent or misuse statement in the README. Cloning someone's face or voice needs their permission.
- He already has Higgsfield (AI Influencer, avatars) for this job with no hardware. Revisit only if he
  gets an NVIDIA PC and wants unlimited avatar video.

## 2026-12-04: "Top 10 repos" reel (charlieautomates), installed as project skills

All 10 repos exist (shallow-cloned and read on 2026-12-04). Installed skills live in `.claude/skills/`
on `main`, so every new session in this repo can use them. Each folder keeps its upstream LICENSE.

| # | Repo | License | Verdict | What was installed / why not |
| --- | --- | --- | --- | --- |
| 1 | `cloudflare/security-audit-skill` | MIT | **Installed** `security-audit` | Security review for Clip Studio, Bybit bot, Family Hub |
| 2 | `pingdotgg/t3code` | MIT | Skip | An app to drive Claude Code from any device; the Claude app + Remote Control already does this |
| 3 | `heygen-com/hyperframes` | Apache-2.0 | **Installed** `hyperframes`, `hyperframes-cli` | HTML-to-video (explainers, captions, title cards). CLI runs via `npx hyperframes` (v0.10.11 tested) |
| 4 | `AgriciDaniel/claude-seo` | MIT | **Installed 9 of 29** (`seo`, `seo-audit`, `seo-page`, `seo-technical`, `seo-content`, `seo-schema`, `seo-shopify`, `seo-geo`, `seo-plan`) | For Gumroad/Shopify/Asset Store pages. Paid-API extensions (Ahrefs, DataForSEO...) left out |
| 5 | `vercel-labs/agent-browser` | Apache-2.0 | Skip | Browser CLI for agents; cloud sessions already have Playwright + Chromium |
| 6 | `elementalsouls/Claude-BugHunter` | MIT | Skip | Offensive bug-bounty kit (85 skills); no project needs it, and it's only for programs you're authorized to test |
| 7 | `kajisho5/ffmpeg-skill` | MIT | **Installed** `ffmpeg-skill` (scripts + references) | Local video editing, captions, reframes, loudness. Probe + cut tested OK. Fits Clip Studio |
| 8 | `Jakeschincariol/instagram-agent-skill` | MIT | **Installed** 13 `ig-*` skills | Reels, captions, carousels, DMs, planning. Writing help only; it doesn't post |
| 9 | `mromidev/claude-animated-shorts` | MIT | Skip | One person's workflow for one video; its 36 MB "references" are frames from someone else's channel (copyright + originality rule) |
| 10 | `JDhruv14/line-art-animation` | MIT | **Installed** `line-art-animation` (lib, examples, scripts) | Ink-line SVG animations; TypeScript build checked OK |

Not verified: hyperframes rendering a full video, SEO skills against a live site, IG skills' output quality.

## 2026-12-04: "4 repos" reel (cindie.zhu), web visual effects

These are web libraries, not Claude skills. All four were tried together in one page:
**[Four Web Effects](https://claude.ai/artifact/GgG49tcQB584tMax9k2GiK)** (private artifact).
The working code is saved as the project skill `web-effects-kit` (`.claude/skills/web-effects-kit/`).

| Repo | What it is | License | Notes |
| --- | --- | --- | --- |
| `pmndrs/react-three-fiber` | Three.js as React components | MIT | Very active. Pin three 0.169 + fiber 8 + drei 9 |
| `dashersw/liquid-glass-js` | Apple-style glass buttons (WebGL) | MIT | Not on npm, and last commit was 2025-06. Needed a one-line patch to work alongside other WebGL on the page |
| `ruucm/shadergradient` | Moving 3D gradient backgrounds | MIT | Also has Figma and Framer plugins. Breaks on three 0.187 |
| `paper-design/liquid-logo` | Liquid-metal logo app | **PolyForm Shield** | Don't copy it. Used `@paper-design/shaders-react` LiquidMetal (Apache-2.0) instead. No-code: liquid.paper.design |

Use for: client landing pages, dashboard backgrounds, reel graphics (render to video with hyperframes/Remotion).
Not verified: on a real iPhone (tested in headless Chromium at 390x844 only).

## 2026-12-04: "4 repos that feel illegal" reel (raycfu) + agency-agents

The reel names GitHub **users**, not repos. Their top repos, checked on GitHub:

| User | Main repos | Verdict |
| --- | --- | --- |
| `grqz` | `grqz` (1.9k stars, unclear experiments), forks/plugins of yt-dlp (YouTube downloader) | Skip. yt-dlp is legal software, but downloading other people's videos breaks YouTube's terms. Use it only for videos you own or have rights to |
| `WitherOrNot` | StartAllBack crack, Muse Dash DLC unlock, Windows activation guide | **Won't install.** These are software cracks/piracy |
| `yuliskov` | **SmartTube** (36.9k stars, MIT): YouTube app for Android TV with ad and sponsor skipping | Fine for personal use on an Android TV / Fire TV (sideload from the GitHub releases page). Not a Claude skill, and nothing to install here |
| `TheMythologist` | **GenP** (Adobe crack), android lock-screen cracker, Medium paywall bypass | **Won't install.** Piracy, lock bypassing and paywall bypassing |

### msitarzewski/agency-agents (173k stars, MIT, updated 2026-12-03)
"230 AI employees" = ~320 agent prompt files (personas with workflows), grouped by department.
- Full library copied to `agents-library/agency-agents/` (not auto-loaded, to save context).
- 14 enabled in `.claude/agents/` (renamed to kebab-case; each says where it came from):
  `roblox-systems-scripter`, `roblox-experience-designer`, `roblox-avatar-creator`, `economy-designer`,
  `level-designer`, `narrative-designer`, `ui-designer`, `ux-architect`, `reality-checker`,
  `marketing-tiktok-strategist`, `marketing-instagram-curator`, `marketing-short-video-editing-coach`,
  `mobile-app-builder`, `frontend-developer`.
- To enable another one, copy its `.md` from `agents-library/agency-agents/<department>/` into `.claude/agents/`
  and set `name:` to kebab-case. Their `install.sh` was not run (it deletes folders; manual copy is safer).
- Overlap: the house agents (`game-designer`, `roblox-engineer`, `qa-tester`) still own their projects. The new ones are specialists to call for second opinions.

## 2026-12-04: Finance repos reel (nishantaqc): Qlib, TradingAgents, OpenBB

| Repo | What it is | License | Result |
| --- | --- | --- | --- |
| `microsoft/qlib` | Quant research and backtesting platform (Python) | MIT | Installs on Python 3.12 only (0.9.7). Needs its own data download |
| `TauricResearch/TradingAgents` | Now a **Node** terminal app (v1.0.1): research agent with Equity, Macro, Quant and Risk specialists, cited figures. **Doesn't trade** | Apache-2.0 | `npm i -g @tauric/tradingagents` works. Needs a model key (Anthropic/OpenAI) or a Tauric key |
| `OpenBB-finance/OpenBB` | Data platform, about 25 sources, includes an **MCP server** | Apache-2.0 | `pip install openbb` 5.0 works. Data sites are blocked in the cloud, so run it on the PC |

Saved as the project skill `finance-research-stack`. It holds the setup notes plus 16 TradingAgents research playbooks
(technical analysis, risk assessment, thesis review...) that work now with any data. Rule: research only, never wired
to the Bybit gate or a trading key.

## 2026-12-13: "The Four Horsemen" reel (jens.heitmann): coding-agent skill packs

All four checked by cloning on 2026-12-13 (gh API is limited to our own repo here, so star counts weren't re-read).

| Repo | What it is | License | Verdict |
| --- | --- | --- | --- |
| `garrytan/gstack` (YC's CEO) | Slash-command "team" for Claude Code: `/office-hours`, `/autoplan`, `/review`, `/qa` (real browser), `/gstack-ship`, plus a destructive-command guard hook. Publishes its own evals (review panel caught 79% vs 42% of planted bugs, at ~2.4x cost) | MIT | **Install on the PC**, not in this repo: needs Bun, compiles tools and adds hooks to your global Claude settings. Updated today |
| `cursor/plugins` → `pstack` (Lauren Tan, Cursor/React core) | ~60 "rigor" skills (`poteto-mode`, `tdd`, `blast-radius`, `unslop`, 30 engineering principles); multi-model by design | MIT | **Optional, PC**: `/plugin marketplace add cursor/plugins` then `/plugin install pstack@cursor-plugins`. Overlaps gstack; pick one |
| Karpathy → `forrestchang/andrej-karpathy-skills` | One short rule set from Karpathy's post on LLM coding mistakes: think first, keep it simple, surgical changes, verifiable goals | MIT (per README) | **Installed** as `karpathy-guidelines` |
| `mattpocock/skills` | Small, composable engineering skills (no process lock-in) | MIT | **Installed 7**: `diagnosing-bugs`, `tdd`, `grill-me`, `handoff`, `prototype`, `improve-codebase-architecture`, `wait-what`. Skipped his `code-review` (name clash with the built-in one) and the ones that post to an issue tracker |

Note: the "Andrej Karpathy" card in the reel is a person, not a repo; the popular repo built from his advice is forrestchang's.
Not verified: gstack and pstack running (they're PC installs); the installed skills' effect on output quality.
