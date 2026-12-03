# Weekly extreme-shock reversal in metal futures

Draw `draw-1202000759`: a revise draw for `metals-weekly-reversal` (weekly strategy in the futures market). This revision keeps `metals-weekly-reversal` published unchanged and addresses the turnover and cost failure that destroyed it (#1106). This thesis is committed before any test.

## In brief

- **Claim:** Only large weekly drops in metals reverse, so trading only those cuts costs.
- **Rule:** Each week, hold the worst of GC, SI and HG when its standardised 5-day drop is extreme, else bills.
- **Result:** Sharpe -0.14 and -0.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 48%; rejected.

## What failed in `metals-weekly-reversal`

`metals-weekly-reversal` (#1106) bought the worst trailing five-day decliner among COMEX `GC`, `SI` and `HG` every week whenever any metal was below zero, and held bills otherwise. It failed completely (`rejected`, DSR 0.042, −93.7% net total / −10.0%/yr vs +5.8%/yr for 1/N metals) for two concrete reasons:

1. **Extreme turnover on routine weekly noise.** Triggering on any negative five-day return (`< 0`) kept the strategy invested 68.4% of weeks and rotated almost the entire book every week (20.1% turnover per rebalance, 180.4% cumulative costs). On Yahoo continuous futures with 33 to 53 bps range-estimated spreads and contract rolls, rotating on small dips wiped out capital.
2. **Unstandardized ranking across different volatilities.** Raw five-day returns let high-volatility silver (`SI`) dominate the worst-performer slot even during ordinary fluctuations, rather than isolating genuine liquidity-provision shocks across gold, silver and copper.

## The claim

At the start of each week, compute each metal's trailing five-day return standardized as a z-score over its trailing 63 daily bars (`GC`, `SI`, `HG`). Hold long the single metal with the most negative z-score only when that z-score is below −1.5 (an extreme weekly sell-off relative to recent volatility). Hold three-month Treasury bills (`DTB3`) in all other weeks. Restricting entries to genuine −1.5σ sell-offs slashes turnover and cost drag, puts gold, silver and copper on equal volatility footing, and isolates Kang, Rouwenhorst and Tang's (2020) short-term liquidity-provision bounce, earning a positive net excess return over `cash`.

## The mechanism

Kang, Rouwenhorst and Tang (2020, #1107) attribute short-term weekly reversals in commodity futures to impatient liquidity demand from speculators rather than routine price drift. Small weekly dips reflect normal noise or fundamental updates and do not compensate a liquidity provider for paying bid-ask spreads and contract rolls. Extreme weekly sell-offs (beyond 1.5 standard deviations below recent five-day returns) reflect forced liquidations and stop-loss cascades where liquidity providers demand a large temporary price concession that rebounds over the next week.

Those who lose to the rule are leveraged speculators forced to liquidate into thin liquidity during sharp weekly drops.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A tale of two premiums: The role of hedgers and speculators in commodity futures markets. *The Journal of Finance* 75(1), 377–417. Already covered by open literature issue #1107.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics* 105(1), 1–28 (`docs/literature/weekly-reversal-lehmann.md`, already reviewed).
- `registry/strategies/metals-weekly-reversal.md` (#1106), whose unconditional `< 0` trigger lost −93.7% net to weekly futures turnover.
- The 63-bar (quarter-year) z-score window and −1.5σ shock threshold are un-tuned choices fixed before testing to isolate extreme weekly sell-offs while keeping enough events across 26 years (~1,368 weeks).

## The exact rule

- Tickers: `GC` (gold), `SI` (silver) and `HG` (copper), Yahoo Finance continuous front-month futures (`CL` remains excluded for its −37.63 close on 2020-04-20, #1069).
- Horizon: `weekly`. The rule acts at the start of each week.
- Parameters: `lookback: 5`, `z_window: 63`, `threshold: -1.5`, `zero: 0`, `holdings: 1`.
- Signal (`score`): `difference(value(zero), zscore(return(price, lookback), z_window))` (higher score means a more extreme negative weekly shock).
- Condition (`when`): `zscore(return(price, lookback), z_window) < $threshold`.
- Sizing: `weights: equal`, `side: long`, `top: holdings` (100% in the single most oversold metal below −1.5σ; 100% three-month Treasury bills otherwise).
- Benchmark: `cash` (FRED three-month Treasury bill rate, `DTB3`), because an extreme-shock liquidity-provision rule sits in bills most weeks.

## The result expected, and what refutes it

Expected: far lower turnover and cumulative costs than `metals-weekly-reversal`, mean gross exposure around 10% to 20%, a larger gross next-week bounce per trade than `metals-weekly-reversal`'s +30.82 bps/wk, and positive net excess return above `cash`.

Refuted if the gross next-week return on −1.5σ shock weeks is at or below zero (or no stronger than `metals-weekly-reversal`), if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95, or if costs still take more than Carver's one-third limit of gross Sharpe.

## The result

The test: `scripts/backtest.py metals-weekly-reversal-shock`, on Yahoo Finance continuous front-month bars for `GC`, `SI` and `HG` from 2000-08-31 to 2026-12-01 (6,594 periods, 26.2 years), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.492 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over `cash` after costs and UK tax is −0.000062 a period.

| Metric | `metals-weekly-reversal-shock`, net | Cash (`DTB3`) | `metals-weekly-reversal` (unconditional) |
| --- | --- | --- | --- |
| Total | −17.0% | +47.1% | −93.7% |
| A year | −0.7% | +1.5% | −10.0% |
| Volatility | 11.5% | 0.2% | 23.2% |
| Sharpe ratio | −0.00 | +9.79 | −0.34 |
| Max drawdown | −47.8% | 0.0% | −96.6% |

Mean gross exposure was 14.4% (inside the 10% to 20% range expected), and turnover dropped nearly fourfold from 20.1% to 5.6% a rebalance. Cumulative costs fell in half from 180.4% to 89.9% of capital, yet still took 101% of the gross Sharpe ratio (`trading speed` fail, above Carver's one-third limit).

**The signal before costs.** Across the 202 weekly −1.5σ shock picks (evenly balanced across all three metals thanks to z-score scaling), the gross next-week bounce was weaker than `metals-weekly-reversal`'s unconditional +30.82 bps/wk and weaker than 1/N metals' +22.53 bps/wk:

| Shock picks (weekly gross, close-to-close) | Weeks | Mean (bps/wk) | SD (bps/wk) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- |
| All −1.5σ shock picks | 202 | +13.67 | 399.76 | +0.49 | 53.96% (t = +1.13) |
| `GC` (gold) | 61 | +17.48 | 213.77 | +0.64 | 52.46% |
| `SI` (silver) | 62 | −3.53 | 516.47 | −0.05 | 56.45% |
| `HG` (copper) | 79 | +24.22 | 409.52 | +0.53 | 53.16% |

**The thesis did not hold.** The −1.5σ volatility-standardized filter cut turnover nearly fourfold and kept losses far smaller than `metals-weekly-reversal` (−17.0% vs −93.7%), but failed every profitability gate: the gross bounce on extreme shocks was weak (+13.67 bps/wk, t = +0.49, with `SI` averaging −3.53 bps/wk), costs still ate 101% of gross Sharpe, and net return trailed Treasury bills (−0.7%/yr vs +1.5%/yr). Together with #1106, this shows that price-return-only weekly reversal across COMEX metals is too weak to survive futures trading and roll costs.

## What it did without

- **CFTC Commitment of Traders (COT) data.** Testing Kang, Rouwenhorst and Tang's (2020) liquidity-provision premium directly requires weekly CFTC trader-position changes rather than price-return proxies (#1107).
- **Broader commodity cross-section and quoted futures spreads.** Three metals leave few independent shock weeks (202 across 26 years), and Yahoo's continuous futures add roll jumps and 33 to 53 bps range-estimated spreads. Even with live 2 to 3 bps CME spreads, a +13.67 bps/wk (t = +0.49) bounce over ~8 trades a year adds under +0.9%/yr gross with 11.5% volatility.

## Literature issues opened

- None: Kang, Rouwenhorst & Tang (2020) is already covered by open issue #1107, and Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.
