# Put-writing on the S&P 500 while the VIX is above realised volatility

Draw `draw-1224102957`: a revise draw for `put-write-variance-managed`, a weekly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** Holding S&P 500 put-writing only while the VIX exceeds realised volatility beats buy-and-hold and improves timing over inverse-variance scaling.
- **Rule:** Each week, hold `CBOE-PUT` at 100% while `VIXCLS` exceeds `SPY`'s 21-day realised volatility, and bills otherwise.
- **Result:** Sharpe +0.61 against CBOE-PUT's +0.51 from 2007 to 2026, with a drawdown of 30% against 37%; candidate.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money S&P 500 put sold each month) at 100% while the VIX exceeds `SPY`'s 21-day realised volatility. Hold three-month Treasury bills otherwise. This revision replaces the parent unit's blind inverse-variance scaling with a variance risk premium gate. It should earn a higher net Sharpe ratio and a smaller maximum drawdown than `CBOE-PUT` bought and held, and beat the parent unit on exposure-adjusted timing.

## The mechanism

`put-write-variance-managed` cut its `CBOE-PUT` share to `min(1, 0.10² / σ²)` each week from trailing 21-day realised variance alone. That rule reached `candidate` and cut maximum drawdown from 37.2% to 14.1%, yet it failed two checks. Its monthly Sharpe ratio trailed `CBOE-PUT` by 0.015 (p = 0.59), and its exposure-adjusted timing landed at the 23.5th percentile (p = 0.77).

The parent write-up diagnosed the flaw. In moderate turbulence, when the rule cut its share to between 0.25 and 1.0, `CBOE-PUT` earned +19% to +23% a year over bills. Realised variance stayed elevated after a drop, so blind scaling cut the book right when option premia were richest. The parent rule never checked whether implied volatility paid for the risk.

A put seller earns the variance risk premium: implied volatility minus subsequent realised volatility. Buyers pay above fair value for crash insurance in normal and moderately tense weeks. When a shock unfolds and realised volatility surges past the VIX, the premium turns negative and short puts lose heavily. Reading the VIX against trailing realised volatility separates those two states. The rule stays 100% invested when options are dear, including post-drop rebounds where the VIX stays above realised volatility. It exits to bills when realised volatility exceeds the VIX. The other side is the investor who holds a fixed put-write position through negative variance premia. It also includes the insurer who buys puts when implied volatility is rich.

The case against this rule is also clear. A sudden crash can hit while the VIX is still above trailing 21-day realised volatility, so a weekly binary gate exits after the first drop. Because the gate is 0 or 1, it holds full size until realised volatility overtakes the VIX. That delay can leave a deeper drawdown than continuous scaling.

## The sources

- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), pp. 4463–4492. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample runs from January 1990 through December 2007 (`sample_end: 2007-12-31`, `published: 2009`). It shows that option-implied variance minus realised variance predicts S&P 500 excess returns, peaking at one quarter. The paper tests monthly equity returns with five-minute intraday realised variance, not a weekly put-writing index with daily closes.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Its sample runs from January 1996 through February 2003 (`sample_end: 2003-02-28`, `published: 2009`). It documents the negative realised-minus-implied variance spread on S&P 500 options.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. *Journal of Finance* 72(4), pp. 1611–1644. Reviewed in `docs/literature/volatility-managed-portfolios.md`. This was the parent unit's source (`sample_end: 2015`, `published: 2017`).
- **Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020).** On the Performance of Volatility-Managed Portfolios. *Journal of Financial Economics* 138(1), pp. 95–117. Reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. It shows that unconditional variance scaling helps about as often as it hurts in real time.

**Hindsight.** I read the full result of `put-write-variance-managed`, including its breakdown by position share across 2007 to 2026. I also know that `cboe-cndr-variance-premium` tested this same VIX-over-realised-volatility gate at a quarterly horizon on `CBOE-CNDR`. The harness rejected it, though its net Sharpe ratio rose slightly from +0.19 to +0.23. Counting this unit in the `put-write-variance-managed` family adjusts the deflated Sharpe ratio for both trials.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` includes any `CBOE-` ticker yet. The rule reads `SPY` only to compute its trailing 21-day realised volatility and never trades it. So this thesis uses no dependency-graph edge.

## The exact rule

- **Ticker:** `CBOE-PUT`. **Reads:** `SPY` (never traded). **Dataset:** FRED `VIXCLS` (as known at each bar).
- **Benchmark:** `CBOE-PUT` bought and held.
- **Family:** `put-write-variance-managed` (trial 2 of the family).
- **Rebalance:** weekly, on daily bars.
- **Condition (`when`):** `ratio(series(fred.VIXCLS), volatility(ticker(SPY), window)) > $annual`.
- **Sizing:** `weights: equal`, `side: long` (100% `CBOE-PUT` when true, 100% three-month Treasury bills when false).
- **Parameters:** `window: 21` trading days (one trading month, matching the parent unit and the VIX's 30-calendar-day horizon). `annual: 1587.45` (`100 × √252`), which puts daily return standard deviation in the VIX's annualised percentage units. I tune neither parameter.

## The result expected, and what refutes it

Expected: `CBOE-PUT` stays invested in roughly 80% to 90% of weeks, including moderate-turbulence rebounds where `put-write-variance-managed` cut too hard. It steps out into bills during active volatility spikes. That should raise net return and exposure-adjusted timing over the parent unit while still cutting maximum drawdown below `CBOE-PUT` bought and held.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` bought and held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` bought and held.
- The strategy fails to beat `CBOE-PUT` in Sharpe ratio after `2007-12-31`, the end of Bollerslev, Tauchen and Zhou's (2009) sample.
- The exposure-adjusted timing percentile does not improve over `put-write-variance-managed`'s 23.5th percentile.

## The test

I ran `uv run python scripts/backtest.py put-write-variance-premium --family` on 2026-12-24. The harness evaluated both `put-write-variance-premium` and `put-write-variance-managed` on daily bars from 2007-02-06 to 2026-12-23 (5,003 trading days, 239 months). The run charged quoted spreads, monthly option roll costs, and UK tax. Both records now count 2 trials in the `put-write-variance-managed` family. I changed no parameter after the thesis.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio passes at 0.996 over 2 trials against the 0.95 bar. Maximum drawdown (29.7%) and mean gross exposure (83.0%) also pass. Three checks keep it from `paper trade`. First, `excess after costs and tax` fails: monthly Sharpe over bills trails `CBOE-PUT` by 0.0182 (one-sided p = 0.6126, daily mean excess −0.0052%). Second, `StepM` fails at 10% family-wise error across the two-trial family. Third, `pool candidate` fails (exposure-null p = 0.210 against 0.05).

| 2007 to 2026 | This rule, net | CBOE-PUT held | Parent rule, net |
| --- | --- | --- | --- |
| Total return | +275.4% | +270.3% | +202.4% |
| Return a year | +6.9% | +6.8% | +5.7% |
| Volatility | 11.9% | 13.8% | 8.2% |
| Sharpe ratio | +0.61 | +0.51 | +0.57 |
| Sortino ratio | +0.82 | +0.69 | +0.75 |
| Max drawdown | −29.7% | −37.2% | −14.1% |

- **Exposure and timing:** the rule held `CBOE-PUT` on 83.0% of days (4,152 of 5,003). Against `CBOE-PUT` held at random times with the same exposure, it reached the 79.1st percentile (p = 0.210), up from the parent rule's 23.5th percentile (p = 0.765). Its in-market PSR is 0.997. That improves timing over blind scaling, but it does not clear the 0.05 pool bar.
- **Costs and factors:** trading costs took 10.8% of starting capital, or 4% of gross Sharpe. Fama–French five-factor plus momentum alpha is +0.6% a year (standard error 1.7%).
- **After the source's sample:** across 4,775 trading days after 2007-12-31, raw Sharpe is +0.79 against `CBOE-PUT`'s +0.64 (before 2007-12-31, 228 days: +0.67 against +0.88). Daily mean excess after 2007-12-31 is −0.0004%, so the `after the source` warning fires.
- **Parent unit:** rerunning the family kept `put-write-variance-managed` at `candidate` (DSR 0.993 over 2 trials, StepM failed).

**Did the thesis hold?** None of the four refutation conditions came true. Net Sharpe (+0.61 vs +0.51), annual return (+6.9% vs +6.8%), and maximum drawdown (−29.7% vs −37.2%) all moved in the predicted direction. Post-2007 raw Sharpe (+0.79 vs +0.64) and exposure-adjusted timing (79.1st vs 23.5th percentile) also improved. As the thesis warned, the binary 0/1 gate left a deeper drawdown (−29.7%) than continuous variance scaling (−14.1%). The daily Sharpe gain also disappears in monthly returns (−0.0182 gap, p = 0.61) because daily returns show negative autocorrelation (−0.233). The evidence supports `candidate`, not `paper trade`.

## What it had to do without

- **Intraday realised variance.** Bollerslev, Tauchen and Zhou (2009) build realised variance from five-minute S&P 500 returns. This rule uses `SPY`'s 21-day close-to-close standard deviation (`cboe-spx-intraday-5m` under `wanted`).
- **Pre-2007 history and crisis roll quotes.** Cboe's `PUT` series starts in 2007 and applies one 2008 to 2026 mean roll cost (`cboe-spx-option-chains-1990` under `wanted`).

## Literature

All four cited papers already have reviews in `docs/literature/`, so this draw opens no literature issue.
