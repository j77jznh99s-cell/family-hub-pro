---
name: finance-research-stack
description: Set up and use three open-source finance research tools - OpenBB (market and macro data, with its own MCP server), Microsoft Qlib (quant research and backtesting) and TradingAgents (agentic finance research terminal) - plus 16 research playbooks (technical analysis, risk assessment, thesis review, macro outlook...). Use for market research, backtesting a strategy idea, or a structured analysis for the Trading Agent or Bybit bot projects. Research only, never trading.
---

# Finance research stack

Installed and checked on 2026-12-04. All three are permissive: OpenBB is Apache-2.0, Qlib is MIT, and
TradingAgents is Apache-2.0.

## Hard rules
- **Research only.** Never connect any of these to the Bybit risk gate, an exchange key with trade rights, or the
  bot's order tools. They only inform the owner's or the bot's thinking.
- The house trading rules in CLAUDE.md apply: never weaken the risk gate, and never place live orders without the
  owner's explicit go-ahead.
- Keys go in each tool's own config or environment, never in the repo.
- Backtests and indicators describe the past. Say so whenever a result is shown.

## The tools

| Tool | What it's for | Install (tested) | Needs |
| --- | --- | --- | --- |
| **OpenBB** 5.0 | Data from about 25 sources (Deribit crypto futures and order books, Cboe, FRED, SEC, ECB, IMF, US Treasury, news...) | `python3 -m venv obb && obb/bin/pip install openbb` | Internet access to each source; some sources need a free key |
| **Qlib** 0.9.7 | Quant research: datasets, ML models, backtests | Python **3.12** (no 3.13 wheel): `uv venv -p 3.12 q && VIRTUAL_ENV=q uv pip install pyqlib` | Market data downloaded into its own format; crypto data has to be brought in yourself |
| **TradingAgents** 1.0.1 | Terminal research agent with Equity, Macro, Quant and Risk specialists; every figure is cited. It does not trade | `npm i -g @tauric/tradingagents`, then run `tradingagents` | A model key (Anthropic, OpenAI...) or a Tauric key; Tauric key for filings and news |

Skip TradingAgents' `curl ... | sh` installer; npm is enough.

### OpenBB as a Claude tool (on the owner's PC)
OpenBB ships an MCP server, so Claude can query its data directly:

    obb/bin/openbb-mcp --transport stdio --allowed-categories deribit,fred,news

Add it to Claude Code with `claude mcp add openbb -- /path/to/obb/bin/openbb-mcp --transport stdio`.
OpenBB 5 groups commands by source (`obb.deribit.futures.historical`, `obb.cboe.equity.historical`), not
`obb.equity...` as older tutorials show.

## In cloud sessions
The installs work, but the data sites were blocked by this environment's network (Cboe, Deribit, Yahoo).
Run the data steps on the owner's PC. Alternatively, add the hosts to the cloud environment's allowed domains,
and only with the owner's OK.

## Research playbooks (works now, no install)
`references/tradingagents/skills/<name>/playbook.md` contains 16 research methods from TradingAgents (Apache-2.0):
technical-analysis, risk-assessment, thesis-review, scenario-analysis, macro-outlook, market-brief, portfolio-review,
performance-comparison, sector-review, company-snapshot, earnings-preview, earnings-review, filing-review,
dcf-valuation, relative-valuation and full-analysis. The specialist briefs are in `references/tradingagents/agents/`.

They name TradingAgents' own tools (`technicals`, `price_history`, `returns_risk`, `calc`). Use whatever data is
available as stand-ins: OpenBB, the Bybit bot's read-only scripts, or numbers the owner pastes in. Follow the
playbook's method and its rule that every figure is sourced and every inference is marked as one.

Good fits:
- **Bybit bot:** `technical-analysis` and `risk-assessment` for a weekly review of BTC, ETH and SOL, and
  `thesis-review` against `STRATEGY.md`.
- **Trading Agent (forex, review only):** `macro-outlook` and `market-brief`.
