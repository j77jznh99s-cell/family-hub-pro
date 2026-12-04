---
tags: [project, selling, game-assets, marketing, launch]
status: draft, nothing posted or published
updated: 2026-12-04
---
# Game Asset Store - Launch Kit (Daily Streaks Kit)

Launch marketing drafts for the **Daily Streaks Kit** (see [[Game Asset Store]]). Drafts only: nothing here has been posted, scheduled or published.

> [!warning] Gate before any of this goes out
> 1. The owner runs the Studio play-test and `luau tests/Logic.spec.luau` (checklist in `LISTING.md`). **The kit is NOT play-tested yet.** Don't post until it is, and the reels need Studio screen recordings anyway.
> 2. The listing is live on Gumroad and itch.io (itch tagged **AI Generated**).
> 3. After the test, update the "I'm testing it in Studio" lines in the captions and fill in the `{{TESTING LINE}}` in the listing.
>
> No sales, reviews or user numbers exist, so none are used. Money figures in the scripts (300, 1,000) are the kit's **default config values**, not results. Price $9.99 is a test price.

Facts used (all from the kit's `README.md`, `LISTING.md`, `Config.luau` and `DailyStreaksService.luau`): 3 tasks/day from a config pool; per-task reward; all-done bonus 300; milestone every 5th day, 1,000; DataStore with 3 retries, autosave every 120 s, leave + shutdown save, no save after a failed load; progress only from server code; client refresh limited to once a second; panel built in code for touch, keyboard, gamepad; J key; Rojo project + plain-Studio install; unit tests included (not yet run).

**Voice:** no `~/.claude/instagram/voice.md` exists and ig-reel says to infer it from three of the owner's own reels. None were available, so these use a plain, first-person dev voice. The owner should read each out loud and change any line they wouldn't say.

---

## 1. Reels (aimed at Roblox devs)

Shared notes for all three:
- 1080x1920. Keep on-screen text inside the safe zone: y 230 to 1440, and clear of the right 230 px. Hook card is up at frame 1.
- Burn in captions for the spoken lines (most people watch muted first).
- Footage: Studio screen recordings (code editor, the panel in a test place, the Output window). All of it has to be captured **after** the owner's play-test.
- Every reel has one ask. Reels 1 and 3: comment STREAK (owner DMs the link by hand; no link in captions). Reel 2: save.

### Reel 1: "One line, 3 tasks" (offer / teach)

**Hooks (scored with `hookscore.py`)**
| Score | Formula | Spoken | On screen |
| --- | --- | --- | --- |
| **85.8 STRONG** | #2 Negative Command | "Stop losing players on day 2." | `DAY 2 PLAYERS GONE?` |
| 75.7 STRONG | #14 The Callout (loose) | "Your players quit on day 2 because there's no reason to come back tomorrow." | `NO REASON TO RETURN` |
| 40.4 WEAK | #18 Cold Open Demo | "Watch me add a daily task to a Roblox game with one line of code." | `1 LINE = DAILY TASK` |

Shooting #2: short, concrete, and aimed straight at a dev's worry. Note it's a framing, not a promise of retention numbers.

**Spoken script** (34.2 s, 14 beats at 165 wpm, ig-human score 79.3 PASS)
```
Stop losing players on day 2.
Give them 3 daily tasks with one line of code.
Here's the line.
DailyStreaks dot track, player, collect, 1.
You put it wherever your game already hands out coins.
That's the hookup.
Every player gets 3 tasks a day from a list you write.
Each one pays.
Finish all 3 and you get a 300 coin bonus.
Come back tomorrow?
Your streak goes up, and every 5th day pays 1,000.
Phone, PC, console.
Daily Streaks Kit, $9.99. Comment STREAK and I'll send it.
One line, day 2.
```

**Beat sheet + on-screen text**
| Time | Beat | Visual | On-screen card (6 words max) |
| --- | --- | --- | --- |
| 0:00 | HOOK | Fast zoom on the Daily panel opening in a test place | `DAY 2 PLAYERS GONE?` |
| 0:02.2 | promise | Cut to code editor, cursor blinking | `3 DAILY TASKS. 1 LINE.` |
| 0:05.8 | | Type the line | `HERE'S THE LINE` |
| 0:06.9 | | Line highlighted | `track(player, "collect", 1)` |
| 0:09.1 | | Cut to your coin pickup code, line pasted in | `PASTE WHERE COINS DROP` |
| 0:12.7 | | Play mode starts | `DONE` |
| 0:13.8 | MID (4.4 s, cut halfway) | Config.luau pool, then the panel with 3 tasks | `YOUR LIST` then `3 TASKS A DAY` |
| 0:18.2 | | Progress bar fills | `EACH ONE PAYS` |
| 0:19.3 | | All-done toast | `+300 ALL DONE` |
| 0:22.9 | | Countdown on the panel | `COME BACK TOMORROW?` |
| 0:24.0 | | Streak counter ticks | `5TH DAY: +1,000` |
| 0:27.6 | | Quick cuts: phone emulator, PC, gamepad | `PHONE / PC / CONSOLE` |
| 0:28.7 | | Kit title card | `DAILY STREAKS KIT $9.99` |
| 0:32.7 | CTA + loop | Back to the line of code | `COMMENT STREAK` |

```
REEL READY (draft)
hook:       #2 Negative Command, scored 85.8 STRONG
length:     34.2s across 14 beats at 165 wpm (target 35)
on-screen:  14 cards
beats.py:   1 flag, beat 7 at 4.4s, handled with a mid-beat cut
humanizer:  0 artefacts stripped, human score 79.3 PASS
```

### Reel 2: "The bug that wipes streaks" (teach)

**Hooks**
| Score | Formula | Spoken | On screen |
| --- | --- | --- | --- |
| **81.4 STRONG** | #3 Nobody Tells You | "Nobody tells you this wipes 20 day streaks." | `THIS WIPES STREAKS` |
| 75.1 STRONG | #10 If This, Then Watch | "If your players ever lost a 20 day streak, this 30 seconds fixes it." | `LOST A 20 DAY STREAK?` |
| 53.8 OK | #1 Cost Confession (variant) | "One failed DataStore load can wipe a 20 day streak. Here's the 1 rule that stops it." | `1 FAILED LOAD` |

Shooting #3. "20 day" is an example streak length, not a real player's data.

**Spoken script** (33.8 s, 12 beats, ig-human 75.7 PASS)
```
Nobody tells you this wipes 20 day streaks.
A DataStore load fails once.
Your script doesn't notice, so it hands the player a blank profile.
They keep playing for 2 minutes.
Then autosave fires and the blank profile wins.
Their streak's gone.
They had 20 days in a row, and now they've got no reason to log in.
Here's my rule.
If the load fails, that session never saves, not even once.
I retry 3 times.
Still failing, I leave their data alone.
Save this before your game wipes a 20 day streak.
```

**Beat sheet + on-screen text**
| Time | Beat | Visual | On-screen card |
| --- | --- | --- | --- |
| 0:00 | HOOK | Streak counter "20" snapping to "0" (mock-up in the test place) | `THIS WIPES STREAKS` |
| 0:02.9 | | Output window, red load error (simulated) | `LOAD FAILS ONCE` |
| 0:04.7 | (4.4 s, cut halfway) | Diagram: empty profile box, then player avatar | `SCRIPT DOESN'T NOTICE` then `BLANK PROFILE` |
| 0:09.1 | | Timer graphic 2:00 | `2 MINUTES LATER` |
| 0:11.3 | | "Autosave" label stamps over the real data | `BLANK OVERWRITES REAL` |
| 0:14.2 | | Streak 0 | `STREAK: GONE` |
| 0:15.3 | MID (5.8 s, two cuts) | Streak 20 to 0, then empty lobby shot | `20 DAYS` then `NO REASON TO RETURN` |
| 0:21.1 | | Cut to code | `THE RULE` |
| 0:22.2 | | Highlight the no-save-after-failed-load check | `LOAD FAILED = NEVER SAVE` |
| 0:26.2 | | Retry loop highlighted | `RETRY 3 TIMES` |
| 0:27.6 | | Saved data untouched | `THEN HANDS OFF` |
| 0:30.2 | CTA + loop | Kit title card | `SAVE THIS` / `DAILY STREAKS KIT` |

Flags from `beats.py`: beats 3 and 7 run past 4 s; both get a cut inside the beat. Loop: last line repeats "20 day" and "wipes" from the hook.

```
REEL READY (draft)
hook:       #3 Nobody Tells You, scored 81.4 STRONG
length:     33.8s across 12 beats at 165 wpm (target 35)
on-screen:  12 cards (+2 mid-beat swaps)
humanizer:  0 artefacts stripped, human score 75.7 PASS
```

### Reel 3: "Stop trusting the client" (opinion)

**Hooks**
| Score | Formula | Spoken | On screen |
| --- | --- | --- | --- |
| **80.2 STRONG** | #2 Negative Command | "Stop trusting the client with 3 daily quests." | `DON'T TRUST THE CLIENT` |
| 59.8 OK | #10 If This (loose) | "Exploiters can fake your daily quest progress in 1 line. Here's how to stop them." | `FAKED IN 1 LINE` |
| 42.6 WEAK | #11 Numbered With A Favourite | "Four things a daily streak system has to do. Number three is the one most devs skip." | `4 MUSTS. #3 SKIPPED` |

Shooting #2. The claim is a general Roblox rule (a client-trusted remote can be fired by an exploiter), not a claim about anyone's game.

**Spoken script** (36.0 s, 11 beats, ig-human 80.0 PASS)
```
Stop trusting the client with 3 daily quests.
It's 1 remote call.
That's all an exploiter needs to mark your tasks done if the server believes it.
So my kit's server counts all 3.
You call track from your server code when a coin gets picked up or a round's won.
The client asks for 1 thing.
A refresh of the panel, and only once a second, so spam does nothing.
Rewards pay out server side.
Nobody grants themselves 300 coins from a LocalScript.
Daily Streaks Kit, $9.99. Comment STREAK for the link.
And stop trusting the client.
```

**Beat sheet + on-screen text**
| Time | Beat | Visual | On-screen card |
| --- | --- | --- | --- |
| 0:00 | HOOK | Panel showing 3/3 done instantly (staged) | `DON'T TRUST THE CLIENT` |
| 0:02.9 | | Code: a bad client-side "complete" remote (written for the demo, not real) | `1 REMOTE CALL` |
| 0:04.4 | (5.5 s, cut halfway) | Fire it, tasks tick | `EXPLOITER FIRES IT` then `TASKS DONE. NO PLAY.` |
| 0:09.8 | | Cut to kit server code | `SERVER COUNTS ALL 3` |
| 0:12.4 | MID (6.2 s, two cuts) | Coin pickup code with `track`, then round-win code | `track() ON COIN PICKUP` then `track() ON ROUND WIN` |
| 0:18.6 | | Client script | `CLIENT: 1 JOB` |
| 0:20.7 | (5.1 s, cut halfway) | The once-a-second refresh check highlighted | `REFRESH ONLY` then `ONCE A SECOND MAX` |
| 0:25.8 | | Server reward code | `REWARDS: SERVER SIDE` |
| 0:27.6 | | | `NO FREE 300 COINS` |
| 0:30.6 | | Kit title card | `COMMENT STREAK` |
| 0:34.2 | loop | Back to hook frame | `DON'T TRUST THE CLIENT` |

```
REEL READY (draft)
hook:       #2 Negative Command, scored 80.2 STRONG
length:     36.0s across 11 beats at 165 wpm (target 35)
on-screen:  11 cards (+3 mid-beat swaps)
beats.py:   beats 3, 5, 7 over 4s, each gets a cut inside the beat
humanizer:  0 artefacts stripped, human score 80.0 PASS
```

---

## 2. Captions (ig-caption, linted with ig-human + `caption.py`)

Search terms passed to the linter: "roblox daily rewards", "daily quests", "login streak". Hashtags are labels only (3 each, under the 5 cap). No links in any caption: the link goes in the bio or a DM.

### Reel 1 caption (Job A: the reel carries the hook)
```
Comment STREAK and I'll DM you the link to the Daily Streaks Kit.

It's a Roblox daily rewards system written in Luau. Every player gets 3 daily quests a day from a list you write, a reward for each one, a bonus for finishing all 3, and a login streak that pays a milestone every 5th day.

You hook it up with one line of server code per task. The panel's built in code, so there are no image assets to import, and it works on touch, keyboard and gamepad.

It's code only, $9.99, on Gumroad and itch.io. I'm testing it in Studio before it goes on sale, and the itch page is tagged AI Generated because an AI agent wrote the first draft of the code.

#robloxdev #luau #gamedev
```
`CAPTION READY: job A · first line 65 chars, lands whole · 1 ask (comment STREAK) · 3 hashtags · search 3/3 · linter READY · ig-human 89.4 PASS`

### Reel 2 caption (Job A)
```
Save this before you write your next Roblox daily rewards save script.

The bug: a DataStore load fails, your code treats the player as new, and the next autosave writes a blank profile over their real one. A 20 day login streak is gone and they never did anything wrong.

The rule I use: if the load fails after 3 retries, that session doesn't save at all. Not on autosave, not on leave, not on shutdown. The old data stays untouched until a server can read it properly.

That's how the save code works in my Daily Streaks Kit, a daily quests and streak system for Roblox. The kit's linked in my bio.

#robloxdev #luau #robloxstudio
```
`CAPTION READY: job A · 1 ask (save) · 3 hashtags · search 3/3 · linter READY · ig-human 73.8 PASS`

### Reel 3 caption (Job A)
```
Comment STREAK and I'll DM you the link to my $9.99 Roblox daily quests kit.

If your daily quests count progress on the client, an exploiter can fire your remote and finish all of them without playing. Rule one: the server decides.

In the Daily Streaks Kit the server counts every task. You call track from your own server scripts. The client can only ask the panel to refresh, at most once a second, and rewards are paid on the server.

It's a Roblox daily rewards and login streak system in Luau, code only. I'm play-testing it in Studio before launch.

#robloxdev #luau #gamedev
```
`CAPTION READY: job A · 1 ask (comment STREAK) · 3 hashtags · search 3/3 · linter READY · ig-human 87.8 PASS`

### Carousel caption (Job B: the caption does work)
```
One line of Luau adds daily quests and a login streak to your Roblox game.

DailyStreaks.track(player, "collect", 1) goes wherever your server already hands out coins, kills or wins. The slides show what happens after that.

It is a Roblox daily rewards system. Each player gets 3 daily tasks from a list you write, a reward for each, a bonus for all 3, and a streak that pays every 5th day. The panel is built in code and it works on phone, PC and console.

It's the Daily Streaks Kit, code only, $9.99 on Gumroad and itch.io. I'm play-testing it in Studio before it goes on sale. Comment STREAK and I'll DM you the link.

#robloxdev #luau #gamedev
```
`CAPTION READY: job B · 1 ask (comment STREAK) · 3 hashtags · search 3/3 · linter READY (fixed a second "swipe" ask) · ig-human 87.3 PASS`

**After the Studio test:** change "I'm testing / play-testing it in Studio" to the truth at that point (for example "I play-tested it in Studio on {{date}}").

---

## 3. Carousel: "Daily tasks in one line" (9 slides)

Rendered files: `vault/Attachments/daily-streaks-carousel/slide-01.png` to `slide-09.png` (1080x1350 PNG, about 600 KB total). Colours are the kit's own panel colours from `Config.luau`. Type 32 px and up, text kept 120 px clear of every edge.

| # | Role | Headline | Body |
| --- | --- | --- | --- |
| 1 | COVER | DAILY TASKS IN ONE LINE | A daily quest and login streak system for Roblox, written in Luau. |
| 2 | STAKE | Give them a reason to come back tomorrow | Daily tasks and a streak give them one. You set the tasks and the rewards. |
| 3 | | This is the hookup | Call it from your own server code, wherever something happens. `DailyStreaks.track(player, "collect", 1)` |
| 4 | | 3 tasks a day | Each player gets their own mix from a list you write in Config.luau. Level-gated tasks too. |
| 5 | | Rewards that stack | A reward per task. +300 for finishing all 3. +1,000 every 5th day in a row. All editable. |
| 6 | | Saves that don't wipe | DataStores with 3 retries and autosave every 2 minutes. If a load fails, that session never saves. |
| 7 | | The server decides | Progress only counts on the server. The client can ask for a panel refresh once a second, max. |
| 8 | RECAP | The whole kit | One line per task: track() · 3 daily tasks from your list · Per-task rewards + all-done bonus · Streak milestone every 5th day · Phone, PC and console panel · Safe DataStore saving · Server-checked progress |
| 9 | CTA | Comment STREAK | I'll DM you the link. $9.99 on Gumroad and itch.io. Code only, no models or images. |

**Alt text (cover):** "Dark slide with large white text: Daily tasks in one line. Subtitle: a daily quest and login streak system for Roblox, written in Luau. A green progress bar sits two thirds full."

Notes: the footer says "Daily Streaks Kit" where the skill wants the account handle; no handle is on file, so add it before posting (edit the generator and re-render). The slide copy scored 73.6 REVIEW on ig-human (weakest: VOICE), which is expected for headline-style slide text with no "I"; the caption carries the voice. ig-carousel says to approve copy before rendering; the owner hasn't seen it yet, so the PNGs are a first proof and can be re-rendered after edits.

---

## 4. 7-day posting plan (ig-plan)

Starts the Monday **after** the listing is live. Audience: Roblox devs, many are teens and hobbyists, so evenings local time. Times assume US Eastern (an assumption; no audience data exists). The hour matters far less than the first 2 seconds of each reel.

```
WEEK 1 OF LAUNCH

MON  engage only (20 min, list below)
TUE  7:30pm  REEL      OFFER/TEACH  #2 Negative Command  - Reel 1, one line, 3 tasks
WED  stories only + engage           - Studio clip of the panel, poll "Do you have daily quests yet? yes/no"
THU  7:00pm  CAROUSEL  TEACH        Job B caption        - "Daily tasks in one line", 9 slides
FRI  7:30pm  REEL      OPINION      #2 Negative Command  - Reel 3, stop trusting the client
SAT  -       stories: question box "what daily task would you add?"
SUN  6:00pm  REEL      TEACH/STORY  #3 Nobody Tells You  - Reel 2, the bug that wipes streaks

STORIES  every day, 3 to 5 frames, kit link sticker on Tue, Thu, Fri.
```

Mix check: 3 reels + 1 carousel, never two of the same type in a row. **No PROOF slot this week:** ig-plan wants one post with a real number, and there are no sales or player numbers yet. Add a proof reel only once a real number exists (first sale, first buyer question answered), never invented.

**Engagement round (20 min/day, before posting).** ig-plan wants 10 named accounts. None are named here: picking real accounts needs live research the owner should do, so fill these in:
- 5 reach: larger Roblox scripting/tutorial accounts where devs ask questions.
- 3 peers: small Roblox devs posting devlogs at a similar size.
- 2 buyers: solo devs building simulator/obby-style games who post about retention.
Comment for weeks before any DM; never pitch in a comment.

Owner: reply to every STREAK comment with a DM containing the Gumroad link (no automation set up).

---

## 5. Gumroad listing description (seo-content pass)

**What changed vs `LISTING.md`:** primary phrase "Roblox daily rewards system" now sits in the title and first sentence; added the search phrases "daily quests" and "login streak"; split into scannable H2 sections; added a short Q&A for buyer questions (Rojo, items/XP, models, commercial use); moved the known limits from the README into the listing (trust); added a "How it was made" line that discloses AI authorship and leaves the testing claim blank until the owner tests. Every fact was checked against the kit's files.

**seo-content scores (this skill's heuristic model, not Google data):**
| Factor | Score | Signals |
| --- | --- | --- |
| Experience | 8/20 | Taken from our own game's system, but no screenshots, video or test results yet |
| Expertise | 15/25 | Accurate technical detail (DataStore retries, server authority); no author bio |
| Authoritativeness | 5/25 | New seller, no reviews, no links (honest, can't be faked) |
| Trustworthiness | 22/30 | Price, licence, limits, AI disclosure and code-only note all stated; testing status pending |
| **Content quality** | **50/100** | Main lifts: add Studio screenshots and a short demo video after the test, and the tested date |

Product page coverage: 550 words (floor 300-400 for a complex product). ig-human: 0 artefacts, human score 69.8 REVIEW (weakest: VOICE), which is acceptable for a spec-style listing.

```markdown
# Daily Streaks Kit for Roblox: Daily Quests, Rewards and Login Streaks (Luau)

A drop-in Roblox daily rewards system written in Luau. Each player gets 3 daily quests from a list you write, a reward for each one, a bonus for finishing all 3, and a login streak that pays a milestone every 5th day in a row. You connect it to your game with one line of server code per task:

    DailyStreaks.track(player, "collect", 1)

## What it does
- **3 daily tasks per player**, rolled from your own pool in `Config.luau`. Each player gets their own mix, and the same tasks on every server all day.
- **Rewards**: a reward per task, an all-done bonus (default 300) and a streak milestone bonus (default 1,000 every 5th day). Paid into a leaderstats value, or through `TaskCompleted` and `AllCompleted` signals so you can give items or XP instead.
- **Login streak**: finish every task in a day and the streak goes up. Miss a day and it resets to 0. The best streak is kept.
- **Daily reset** at the hour you choose (UTC).
- **Ready-made panel** built in code, with no image assets: countdown, streak, progress bars and pop-up messages. Works with touch, mouse and keyboard, and gamepad. Press J or tap the Daily button.
- **Level-gated tasks** (`minLevel`) and **task boards**: tag any part `DailyTaskBoard` and it gets a prompt that opens the panel.

## Built to not lose player data
- One DataStore key per player, with 3 retries on load and save.
- Autosave every 2 minutes, plus a save when the player leaves and when the server shuts down.
- If a load fails, that session never saves, so a blank profile can't overwrite real data.

## Built to not be faked
- Progress only comes from your server code. The client can only ask to refresh the panel, at most once a second.
- Rewards are paid on the server.

## What you get
- Luau source: Config, Logic, the server service, a starter Script and the client panel
- An example script showing how to hook it into a game
- Unit tests for the task and streak logic
- A Rojo project file, plus step-by-step install for plain Studio (no Rojo needed)
- README and licence

## Questions
**Do I need Rojo?** No. The README has copy-and-paste steps for plain Studio.

**Can I give items or XP instead of coins?** Yes. Set `Config.LeaderstatName = nil` and use the two signals.

**Does it include models or images?** No. It's code only, and it needs a Roblox experience to drop into.

**Can I use it in a paid game?** Yes, in any number of your games, including commercial ones. You can't resell or share the kit's files.

**Known limits:** saves are last-write-wins with no session locking. If a player joins a second server within seconds of leaving the first, they could lose up to 2 minutes of task progress. Text is English only, and every string can be edited.

## How it was made
An AI coding agent wrote the code, rewritten from a daily-task system in our own game project, and a person reviewed it. {{TESTING LINE: fill in only after the owner's Studio play-test, e.g. "Play-tested in Roblox Studio on DATE."}}

**Price:** $9.99
```

---

## 6. Product JSON-LD for a future landing page (seo-schema)

Only verified facts. No `aggregateRating` or `review` (there are none, and fake ones are never allowed). Put it in the server-rendered HTML, not injected by JavaScript.

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Daily Streaks Kit for Roblox",
  "description": "A Roblox daily rewards system written in Luau: 3 daily quests per player from your own list, per-task rewards, an all-done bonus, and a login streak with a milestone every 5th day. Code only.",
  "category": "Game development > Roblox scripts",
  "keywords": "roblox daily rewards, roblox daily quests, login streak, luau, roblox scripts",
  "offers": {
    "@type": "Offer",
    "price": "9.99",
    "priceCurrency": "USD"
  }
}
```

Validation: parses as JSON; `@context` and `@type` present; Product has `offers` (one of the three Google needs); price is a string with an ISO currency; no placeholders inside the JSON.

**TO CONFIRM before adding (left out on purpose):**
- `url` (landing page) and `offers.url` (the Gumroad or itch.io page) once they exist.
- `image` (absolute URL of a real screenshot from the Studio test). Google wants an image for product snippets.
- `offers.availability` (`https://schema.org/InStock`) only once the product is on sale.
- `brand` / `seller` (`Organization` with the store name), once the owner picks a store name.
- `priceValidUntil` if $9.99 stays a test price with an end date.

---

## Skill notes (what ran, what was skipped)
- **ig-reel:** `hookscore.py` and `beats.py` ran on every hook and script. Skipped: reading or writing `~/.claude/instagram/voice.md` (doesn't exist, and no owner reels to infer from), `swipe.md` (no ig-viral run), and logging to `~/.claude/instagram/log.md` (needs the owner's "yes", and it's outside the repo).
- **ig-human:** `humanize.py` + `detect.py` ran on all scripts, captions, slide copy and the listing. Scores are local heuristics, not GPTZero or similar.
- **ig-caption:** `caption.py` linted all four captions to READY.
- **ig-carousel:** rendered with headless Chrome from generated HTML. The skill wants copy approval before rendering; treat the PNGs as proofs.
- **ig-plan:** no `plan.md` written to `~/.claude/instagram/` (vault is the memory home). No real accounts named for the engagement list.
- **seo-content:** scored by hand against the skill's rubric. The bundled `content_humanize.py` and `seo_updates.py` weren't available (`CLAUDE_PLUGIN_ROOT` not set); ig-human did the same cleanup. DataForSEO keyword volumes skipped (paid API), so the search terms are judgement, not data.
- **seo-schema:** no live page to detect or validate against; generated only. Rich Results Test not run (needs a live URL).

## Tasks
- [ ] **Owner:** Studio play-test first (gate above). Then record the Studio clips the three beat sheets list.
- [ ] **Owner:** read the three scripts out loud and change any line that doesn't sound like you.
- [ ] **Owner:** add your handle to the carousel footer (or ask an agent to re-render), and fill in the 10 engagement accounts.
- [ ] **Owner:** paste the new listing description into Gumroad/itch, fill in the testing line, and publish (owner only).
- [ ] marketing agent: after week 1, run ig-audit on the real insights and plan week 2.
- [ ] web agent: when a landing page exists, add the JSON-LD plus the TO CONFIRM fields and test it in the Rich Results Test.
