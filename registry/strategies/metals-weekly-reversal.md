# Weekly short-term reversal in metal futures

Draw `draw-1201234251`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

## In brief

- **Claim:** A metal that fell last week recovers as impatient sellers are paid for.
- **Rule:** Each week, hold the worst of GC, SI and HG by 5-day return if it is negative, else bills.
- **Result:** Sharpe -0.49 against the benchmark's +0.37 from 2000 to 2026, with a drawdown of 97% against 61%; rejected.

## The claim

At the start of each week, rank COMEX gold (`GC`), silver (`SI`) and copper (`HG`) futures on their trailing five-day return. Hold long the single worst performer if its trailing five-day return is negative. Hold three-month Treasury bills when all three metals rose over the past week. This rule captures weekly liquidity-provision reversals after impatient selling shocks, earning a positive gross signal and beating 1/N buy-and-hold of the three metals if trading and roll costs do not consume the edge.

## The mechanism

Kang, Rouwenhorst and Tang (2020) decompose commodity futures hedging pressure into two forces acting at different horizons. Long-term hedging pressure reflects commercial hedgers buying price insurance, while short-term weekly position shifts reflect impatient liquidity demand by speculators.

When speculators liquidate positions abruptly over a week, they push futures prices temporarily below fundamental value. Traders who step in to buy last week's steepest decliner provide liquidity and earn a short-term reversal premium as prices rebound over the following week, analogous to Lehmann's (1990) weekly equity reversal (`docs/literature/weekly-reversal-lehmann.md`). Those who lose to the rule are impatient speculators and stop-loss sellers demanding immediacy during weekly drawdowns.

Crude oil (`CL`) is excluded because Yahoo's `CL=F` series includes the real negative settlement price of −37.63 on 2020-04-20, which breaks percentage-return calculations (#1069). The rule stays long-only (holding bills when all three metals rose) to avoid short-drift capital ruin (#1069) and keep UK tax in scope.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A tale of two premiums: The role of hedgers and speculators in commodity futures markets. *The Journal of Finance* 75(1), 377–417. <https://doi.org/10.1111/jofi.12845>. Only its citation, RePEc record and summary findings were read here. A literature issue will be opened for a full review.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics* 105(1), 1–28 (`docs/literature/weekly-reversal-lehmann.md`, already reviewed), which documents weekly return reversals in equities and warns that transaction costs often absorb them.
- The five-day lookback and long-only top-1 loser selection are un-tuned choices fixed before testing to match the weekly draw horizon.

## The exact rule

- Tickers: `GC` (gold), `SI` (silver) and `HG` (copper), Yahoo Finance continuous front-month futures.
- Horizon: `weekly`. The rule acts at the start of each week.
- Parameters: `lookback: 5`, `zero: 0`, `holdings: 1`.
- Signal (`score`): `difference(value(zero), return(price, lookback))` (higher score means a larger weekly drop).
- Condition (`when`): `return(price, lookback) < $zero` (only hold a metal that actually declined over the past five bars).
- Sizing: `weights: equal`, `side: long`, `top: holdings` (100% in the single steepest weekly decliner, or 100% in three-month Treasury bills if none declined).
- Benchmark: the default, 1/N buy-and-hold of `GC`, `SI` and `HG`.

## The result expected, and what refutes it

Expected: a positive gross reversal spread (last week's losing metal outperforming last week's winning metal over the next week before costs). Because Yahoo's continuous metal futures lack quoted spreads and carry 33 to 53 bps estimated close-high-low spreads plus contract roll costs (`papers/time-series-momentum`), weekly rebalancing is expected to suffer heavy cost drag that may turn net excess return negative.

Refuted as a tradable strategy if mean excess return over 1/N buy-and-hold after costs and tax is at or below zero, if DSR fails 0.95, or if costs consume more than Carver's one-third limit of gross Sharpe. Refuted as an empirical signal if last week's losing metal underperforms last week's winning metal even before costs.

## The result

The test: `scripts/backtest.py metals-weekly-reversal`, on Yahoo Finance continuous front-month bars for `GC`, `SI` and `HG` from 2000-08-31 to 2026-12-01 (6,594 periods, 26.2 years), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.042 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over 1/N buy-and-hold after costs and tax is −0.000651 a period.

| Metric | Strategy, net | 1/N buy and hold |
| --- | --- | --- |
| Total | −93.7% | +342.2% |
| A year | −10.0% | +5.8% |
| Volatility | 23.2% | 21.8% |
| Sharpe ratio | −0.34 | +0.37 |
| Max drawdown | −96.6% | −61.6% |

Mean gross exposure was 68.4%, and turnover was 20.1% a rebalance (nearly full weekly rotation). Costs summed to 180.4% of capital, and the `trading speed` check reported that return before costs was not positive (so costs took all of the Sharpe ratio).

**The signal before costs.** Computing weekly close-to-close gross returns across the 1,368 shared weeks separates the weak underlying reversal signal from the massive futures cost drag:

| Portfolio (weekly gross, close-to-close) | Weeks | Mean (bps/wk) | SD (bps/wk) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Steepest decliner (when negative) | 967 | +30.82 | 375.33 | +2.55 | 54.08% (t = +2.54) |
| Steepest decliner (all weeks) | 1,368 | +27.34 | 352.61 | +2.87 | 54.61% (t = +3.41) |
| Top gainer (all weeks) | 1,368 | +19.24 | 373.66 | +1.90 | 52.12% (t = +1.57) |
| 1/N metals | 1,368 | +22.53 | 286.05 | +2.91 | 54.09% (t = +3.03) |
| Decliner minus gainer spread | 1,368 | +8.10 | 400.16 | +0.75 | 49.20% (t = −0.59) |

**The thesis did not hold as a tradable strategy, and the gross reversal spread was weak.** Last week's losing metal did outperform last week's winning metal before costs (+27.34 vs +19.24 bps/wk), and buying negative decliners averaged +30.82 bps/wk (t = +2.55) versus +22.53 bps/wk for 1/N metals. However, the loser-minus-winner spread of +8.10 bps/wk is statistically insignificant (t = +0.75) across three correlated metals. Inside the harness, rotating weekly across Yahoo continuous futures — where close-high-low spread estimates run 33 to 53 bps plus contract roll charges (`papers/time-series-momentum`) — turned a small gross edge into a −93.7% net wipeout (−10.0%/yr).

## What it did without

- **CFTC Commitment of Traders (COT) data.** Kang, Rouwenhorst and Tang (2020) measure short-term speculator liquidity demand directly from weekly CFTC trader-position changes rather than price returns alone. #1107 asks for a full review and whether to add free CFTC COT data.
- **Broad commodity cross-section and back-adjusted futures.** Three correlated metals give low cross-sectional power, and Yahoo's unadjusted front-month series add roll jumps and wide range-estimated spreads.
- **Quoted futures spreads and futures venue.** Real COMEX front-month bid-ask spreads are a few basis points, far tighter than Yahoo's range-based estimates, though an +8.10 bps/wk spread (t = +0.75) would still struggle to clear even live costs reliably.

## Literature issues opened

- #1107: Kang, Rouwenhorst & Tang (2020), *The Journal of Finance*.
