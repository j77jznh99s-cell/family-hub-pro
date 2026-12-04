import fs from "node:fs";
import { HALT_FILE } from "./paths.js";
import type { BybitClient, CheckStep, GateResult, OrderRequest } from "./types.js";

const LEVERAGE_CAP: Record<string, number> = {
  BTCUSDT: 10,
  ETHUSDT: 5,
  SOLUSDT: 5,
};
const DEFAULT_LEVERAGE_CAP = 5;

/**
 * Exact list of symbols the gate will open or re-leverage, from STRATEGY.md's
 * "Pairs" line. Matching is exact and case-sensitive: "btcusdt", " BTCUSDT"
 * and "" are rejected, not normalised, so a case variant can never slip past
 * the one-position-per-symbol check. Closes and cancels are not restricted
 * (they reduce risk and must work for any position that exists).
 */
export const ALLOWED_SYMBOLS: readonly string[] = ["BTCUSDT", "ETHUSDT", "SOLUSDT"];

/** STRATEGY.md "Sizing": risk 1% of equity per trade. */
export const RISK_PER_TRADE_PCT = 0.01;
/**
 * Relative slack on the 1% risk rule, so a qty the model computed from a
 * slightly older price (or rounded to the exchange's lot step) is not
 * rejected: the cap is RISK_PER_TRADE_PCT * (1 + RISK_TOLERANCE) of equity,
 * i.e. 1.05% with 0.05. Raising it loosens the gate.
 */
export const RISK_TOLERANCE = 0.05;
/**
 * Largest allowed |mark - stop| as a fraction of mark. STRATEGY.md puts the
 * stop at 1.5x ATR(14) on the 4h chart; for BTC/ETH/SOL that is usually a
 * few percent of price (estimate, not measured against market data), so 10%
 * leaves room for volatile weeks while rejecting "no real stop" values such
 * as a BTC long with stop 0.0001. Raising it loosens the gate.
 */
export const MAX_STOP_DISTANCE_PCT = 0.1;

const DAILY_LOSS_CAP_PCT = 0.05;
const NOTIONAL_CAP_PCT = 0.3;
const PRICE_SANITY_PCT = 0.02;
const MAX_OPEN_POSITIONS = 3;

export function isAllowedSymbol(symbol: unknown): symbol is string {
  return typeof symbol === "string" && ALLOWED_SYMBOLS.includes(symbol);
}

/** Symbol allow-list step shared by checkOrder and checkLeverage. */
function symbolStep(symbol: unknown): CheckStep {
  return {
    name: "symbol_allowlist",
    passed: isAllowedSymbol(symbol),
    detail: { symbol, allowed: ALLOWED_SYMBOLS },
  };
}

export function leverageCapFor(symbol: string): number {
  return LEVERAGE_CAP[symbol] ?? DEFAULT_LEVERAGE_CAP;
}

export interface HaltState {
  halted: boolean;
  /** Set when the halt file could not be checked (then halted is true). */
  error?: string;
}

/**
 * Kill-switch state, failing CLOSED (audit finding 9). Only a definite
 * "no such file" (ENOENT) means not halted; the file existing, or any other
 * error (permission denied, not a directory, I/O error...) means halted.
 * fs.existsSync would turn those errors into "not halted". `stat` is
 * injectable for tests.
 */
export function haltState(
  file: string = HALT_FILE,
  stat: (p: string) => unknown = fs.statSync
): HaltState {
  try {
    stat(file);
    return { halted: true };
  } catch (err) {
    const code = (err as NodeJS.ErrnoException)?.code;
    if (code === "ENOENT") return { halted: false };
    const error = `cannot check halt file ${file} (${code ?? String(err)}); treating as halted`;
    console.error(`[risk-gate] ${error}`);
    return { halted: true, error };
  }
}

function pass(checks: CheckStep[]): GateResult {
  return { approved: true, reason: "ok", checks };
}

function reject(reason: string, checks: CheckStep[]): GateResult {
  return { approved: false, reason, checks };
}

/** True only for a real number above zero (rejects 0, negatives, NaN, Infinity). */
function isPositiveFinite(n: unknown): boolean {
  return typeof n === "number" && Number.isFinite(n) && n > 0;
}

/** True only for a finite leverage of at least 1x. */
function isValidLeverage(n: unknown): boolean {
  return typeof n === "number" && Number.isFinite(n) && n >= 1;
}

/** Fail closed on garbage inputs or exchange data (e.g. Number("") === 0).
 *  Only pushed on failure, so an approved order's checks are unchanged. */
function rejectInput(field: string, value: unknown, checks: CheckStep[]): GateResult {
  checks.push({ name: "input_sanity", passed: false, detail: { field, value } });
  return reject("input_sanity", checks);
}

/**
 * Checks that gate every write, including closures and cancels: the kill
 * switch is a full stop, not just an entry filter.
 */
export function checkHalt(): CheckStep {
  const state = haltState();
  return state.error
    ? { name: "kill_switch", passed: false, detail: { error: state.error } }
    : { name: "kill_switch", passed: !state.halted };
}

/**
 * Full pipeline for a new entry (place_order). Runs in the fixed order the
 * strategy contract requires; the model never sees which check tripped
 * before choosing not to retry, it only sees the final rejection reason.
 */
export async function checkOrder(
  req: OrderRequest,
  bybit: BybitClient
): Promise<GateResult> {
  const checks: CheckStep[] = [];

  const kill = checkHalt();
  checks.push(kill);
  if (!kill.passed) {
    return reject("kill_switch", checks);
  }

  const sym = symbolStep(req.symbol);
  checks.push(sym);
  if (!sym.passed) {
    return reject("symbol_allowlist", checks);
  }

  if (req.side !== "long" && req.side !== "short") {
    return rejectInput("side", req.side, checks);
  }

  // input_sanity: checkOrder is exported, so re-validate even though zod
  // checks these at the MCP boundary.
  if (!isPositiveFinite(req.qty)) {
    return rejectInput("qty", req.qty, checks);
  }
  if (req.price !== undefined && !isPositiveFinite(req.price)) {
    return rejectInput("price", req.price, checks);
  }
  // Every entry must carry a stop loss and a take profit (STRATEGY.md
  // "Execution": attach both to the entry order).
  if (!isPositiveFinite(req.stop)) {
    return rejectInput("stop", req.stop, checks);
  }
  if (!isPositiveFinite(req.take_profit)) {
    return rejectInput("take_profit", req.take_profit, checks);
  }
  const stop = req.stop as number;
  const takeProfit = req.take_profit as number;

  const equity = await bybit.equityUsdt();
  if (!isPositiveFinite(equity)) {
    return rejectInput("equity", equity, checks);
  }
  const todayPnl = await bybit.pnlSinceMidnightUtc();
  if (typeof todayPnl !== "number" || !Number.isFinite(todayPnl)) {
    return rejectInput("todayPnl", todayPnl, checks);
  }
  const dailyLossOk = todayPnl >= -DAILY_LOSS_CAP_PCT * equity;
  checks.push({
    name: "daily_loss_cap",
    passed: dailyLossOk,
    detail: { equity, todayPnl, capPct: DAILY_LOSS_CAP_PCT },
  });
  if (!dailyLossOk) {
    return reject("daily_loss_cap", checks);
  }

  const mark = await bybit.markPrice(req.symbol);
  if (!isPositiveFinite(mark)) {
    return rejectInput("mark", mark, checks);
  }
  // Stop below mark and take profit above it for a long; mirrored for a short.
  const sideOk =
    req.side === "long"
      ? stop < mark && takeProfit > mark
      : stop > mark && takeProfit < mark;
  checks.push({
    name: "stop_tp_side",
    passed: sideOk,
    detail: { side: req.side, mark, stop, take_profit: takeProfit },
  });
  if (!sideOk) {
    return reject("stop_tp_side", checks);
  }

  const stopDistance = Math.abs(mark - stop);
  const stopDistanceOk = stopDistance / mark <= MAX_STOP_DISTANCE_PCT;
  checks.push({
    name: "stop_distance",
    passed: stopDistanceOk,
    detail: { stopDistance, mark, maxPct: MAX_STOP_DISTANCE_PCT },
  });
  if (!stopDistanceOk) {
    return reject("stop_distance", checks);
  }

  const risk = req.qty * stopDistance;
  const riskCap = RISK_PER_TRADE_PCT * (1 + RISK_TOLERANCE) * equity;
  const riskOk = risk <= riskCap;
  checks.push({
    name: "risk_per_trade",
    passed: riskOk,
    detail: { risk, riskCap, equity, pct: RISK_PER_TRADE_PCT, tolerance: RISK_TOLERANCE },
  });
  if (!riskOk) {
    return reject("risk_per_trade", checks);
  }

  const notional = req.qty * mark;
  const notionalOk = notional <= NOTIONAL_CAP_PCT * equity;
  checks.push({
    name: "notional_cap",
    passed: notionalOk,
    detail: { notional, equity, capPct: NOTIONAL_CAP_PCT },
  });
  if (!notionalOk) {
    return reject("notional_cap", checks);
  }

  const leverage = await bybit.leverage(req.symbol);
  if (!isValidLeverage(leverage)) {
    return rejectInput("leverage", leverage, checks);
  }
  const cap = leverageCapFor(req.symbol);
  const leverageOk = leverage <= cap;
  checks.push({
    name: "leverage_cap",
    passed: leverageOk,
    detail: { leverage, cap },
  });
  if (!leverageOk) {
    return reject("leverage_cap", checks);
  }

  const priceOk =
    req.price === undefined ||
    Math.abs(req.price - mark) / mark <= PRICE_SANITY_PCT;
  checks.push({
    name: "price_sanity",
    passed: priceOk,
    detail: { price: req.price, mark, capPct: PRICE_SANITY_PCT },
  });
  if (!priceOk) {
    return reject("price_sanity", checks);
  }

  const positions = await bybit.openPositions();
  const wouldExceedMax = positions.length >= MAX_OPEN_POSITIONS;
  // Case-insensitive on purpose: stricter than exact match if the exchange
  // ever reports a symbol in a different case.
  const alreadyOpenOnSymbol = positions.some(
    (p) => p.symbol.toUpperCase() === req.symbol.toUpperCase()
  );
  const positionCapOk = !wouldExceedMax && !alreadyOpenOnSymbol;
  checks.push({
    name: "position_cap",
    passed: positionCapOk,
    detail: {
      openCount: positions.length,
      max: MAX_OPEN_POSITIONS,
      alreadyOpenOnSymbol,
    },
  });
  if (!positionCapOk) {
    return reject("position_cap", checks);
  }

  return pass(checks);
}

/** close_position only needs the kill switch: risk-reducing closures must
 *  stay available even once the daily loss cap has been hit. */
export function checkClose(): GateResult {
  const checks = [checkHalt()];
  if (!checks[0].passed) {
    return reject("kill_switch", checks);
  }
  return pass(checks);
}

export function checkCancel(): GateResult {
  const checks = [checkHalt()];
  if (!checks[0].passed) {
    return reject("kill_switch", checks);
  }
  return pass(checks);
}

export function checkLeverage(symbol: string, leverage: number): GateResult {
  const checks: CheckStep[] = [checkHalt()];
  if (!checks[0].passed) {
    return reject("kill_switch", checks);
  }

  const sym = symbolStep(symbol);
  checks.push(sym);
  if (!sym.passed) {
    return reject("symbol_allowlist", checks);
  }

  if (!isValidLeverage(leverage)) {
    return rejectInput("leverage", leverage, checks);
  }

  const cap = leverageCapFor(symbol);
  const leverageOk = leverage <= cap;
  checks.push({ name: "leverage_cap", passed: leverageOk, detail: { leverage, cap } });
  if (!leverageOk) {
    return reject("leverage_cap", checks);
  }

  return pass(checks);
}
