# Out-of-the-money covered calls on the S&P 500 only while options are dear

Draw `draw-1224113924`: a revise draw for `covered-call-when-options-dear`, a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling a call above the market, only while options are dear, beats both stocks and selling it all the time.
- **Rule:** Each quarter, hold the 30-delta covered call while the VIX is above SPY's realised volatility over 21 days, else SPY alone.
- **Result:** Sharpe +0.56 against SPY's +0.52 from 1993 to 2026, with a drawdown of 49% against 55%; candidate.

## The claim

At the start of each quarter, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold against it each month) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold `SPY` with no call sold otherwise. From 1993, this earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXMD` bought and held, so the choice of quarters adds value.

## What failed in the parent, and what changes

The parent, `covered-call-when-options-dear`, sells a call at the money. Its Sharpe ratio was +0.46 against `SPY`'s +0.53 from 2002. Its write-up gives the reason: in the 83 quarters when options were dear, `SPY` still beat the covered call by 0.7 points a quarter. The premium did not pay for the rise that was given up.

- **One change:** the call sold is a 30-delta call, which starts above the market, in place of a call at the money. The holder keeps the first part of each month's rise. The signal, its window, its threshold and the quarterly horizon stay the same.
- **A longer sample follows from it.** `CBOE-BXM`'s daily file starts in 2002, and `CBOE-BXMD`'s starts in 1986. So the test can start in 1993, when `SPY` does.

## The mechanism

The buyer of the call pays, on average, more than the call is worth, because the volatility that options price in is above the volatility that follows. Those who buy options for leverage or protection lose to the seller. When the VIX is below realised volatility, the call is priced for less movement than the market has just had, so the rule sells none.

A covered call also changes its stock exposure as the market moves: it holds less after a rise and more after a fall. Israelov and Nielsen call this equity timing, and find that it adds risk with almost no return. It took 26% of the risk of the covered call at the money, and 12% of the risk of one with a call 2% out of the money. So a call further from the money should lose less to this part. It also collects less premium, which is the cost of the change.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends in December 2007, and the paper was published online on 12 February 2009. It is the source of the signal, as in the parent.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Its review is `docs/literature/covered-calls-uncovered.md`. It is the source of the change. Before costs, from 1996 to 2014, it gives a Sharpe ratio of 0.41 for the index with a call 2% out of the money, 0.37 for the one at the money, and 0.32 for the S&P 500.

Neither tests this switch.

**Hindsight.** This rule is a second trial in the parent's family, and I know a lot about its sample:

- The write-up of `sell-calls-uptrend-buy-puts-downtrend` gives `CBOE-BXMD` bought and held a Sharpe ratio of +0.57 against `SPY`'s +0.54 from 1994 to 2026. So I expect the first claim to pass, and passing it is weak evidence. That gain was all before 2010.
- The parent's write-up says that `SPY` beat the covered call at the money in 13 of the 16 quarters with no call sold. The second quarter of 2020 made much of that. The signal is the same here, so the same quarters return.
- The new evidence is the span from 1993 to 2002, and whether the switch adds to `CBOE-BXMD`. I have computed neither.

## What the dependency graph says

`SPY` and `CBOE-BXMD` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold no edge onto either one. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `SPY`. Benchmark: `SPY` bought and held.
- Read without trading: FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(series(yahoo-finance.SPY, Close), window)) > $annual`. When it is true, all in `CBOE-BXMD`. When it is false, all in `SPY`.
- Parameters, all as in the parent: `window: 21` bars, `annual: 1587.45` (100 × √252, which puts a daily standard deviation in the VIX's units), and `one: 1`, which tells the two tickers apart. None is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: the rule sells the call for 80% to 90% of the time. Its volatility is below that of `SPY`, and so is its return. So the check on the mean excess return over `SPY` will probably fail, even if the thesis holds. The Sharpe ratio is near +0.58.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held on the same days.
- In the quarters with no call sold, `SPY` returned no more than `CBOE-BXMD` on average.

## The test

`uv run python scripts/backtest.py covered-call-otm-when-options-dear --family`, on 2026-12-24. It ran on daily bars from 1993-04-02 to 2026-12-23 (8,490 periods), and charged costs and the monthly roll cost. It is the second trial of its family. The spec ran once, as the thesis gives it.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio passes, at 0.999 over 2 trials against the level of 0.95. It tests against zero and not against `SPY`. Two checks fail, and they keep it from `paper trade`:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over `SPY` after costs and tax fails. The rule's monthly Sharpe ratio is 0.038 below `SPY`'s (one-sided p = 0.96), and its mean excess is −0.010% a period.

The table is net of costs and before UK tax. The last column is a reference that I ran once in the same harness, on the same days and with the same costs. It isn't a unit of the registry.

| | The rule | SPY bought and held | CBOE-BXMD bought and held |
| --- | --- | --- | --- |
| Total | +2,366.7% | +2,607.7% | +2,176.6% |
| Return a year | +10.0% | +10.3% | +9.7% |
| Volatility | 16.7% | 18.6% | 15.7% |
| Sharpe ratio | +0.557 | +0.524 | +0.565 |
| Max drawdown | −48.7% | −55.4% | −47.1% |

**Did the thesis hold?** No. One of the four refutation clauses is met:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `SPY`'s | Yes, +0.557 against +0.524 |
| Maximum drawdown smaller than `SPY`'s | Yes, 48.7% against 55.4% |
| Sharpe ratio above `CBOE-BXMD`'s | **No**, +0.557 against +0.565 |
| With no call sold, `SPY` returned more than `CBOE-BXMD` | Yes, by 0.7 points a quarter, but all of it is one quarter |

No Sharpe gap is separated from zero. The 95% interval is −0.06 to +0.10 against `SPY`, and −0.05 to +0.04 against `CBOE-BXMD`. They come from a circular block bootstrap with blocks of 21 days and 4,000 draws, on daily Sharpe ratios times √252.

- **The change of strike did what the thesis said.** The parent was below `SPY`, and this rule is above it before tax. But `CBOE-BXMD` held all the time does that alone, as I knew before the test.
- **The switch adds nothing.** It raises the return by 0.3 points a year and the volatility by 1.0 point. That is what more stock exposure does: the beta to `SPY` is 0.87, against 0.81 for `CBOE-BXMD`.
- **Tax counts against the switch.** The rule changed position 34 times, and each change can realise a gain. After tax, its monthly Sharpe ratio is 0.038 below `SPY`'s. That of `CBOE-BXMD` held throughout is 0.015 above `SPY`'s (one-sided p = 0.18).

**The quarters with no call sold.** There were 22 of 135, 16% of the time. That is inside the expected 10% to 20%. I count each quarter from the day after the rebalance.

| Quarters | Number | `SPY` won | Mean gap, points | Standard error |
| --- | --- | --- | --- | --- |
| No call sold | 22 | 11 | +0.67 | 0.72 |
| Call sold | 113 | 47 | +0.14 | 0.23 |

- Without the second quarter of 2020, when `SPY` won by 12.3 points, the mean gap with no call sold is +0.12 points. I knew of that rebound before the test.
- In the five such quarters before 2002, which the parent could not see, `CBOE-BXMD` won by 0.8 points on average. So the new span gives the signal no support.
- `SPY` rose 2.7% on average in the quarters with no call sold, and 2.9% in the others. So the signal does not find quarters in which stocks do better.

**By span.** These are my own computations from the daily returns over bills, as daily Sharpe ratios times √252. So their level differs from the first table. They chose nothing in the rule.

| Span | The rule | SPY | CBOE-BXMD |
| --- | --- | --- | --- |
| 1993 to 2002 | +0.42 | +0.30 | +0.48 |
| 2003 to 2007 | +0.86 | +0.73 | +0.87 |
| 2008 to 2009 | −0.06 | −0.18 | −0.04 |
| 2010 to 2019 | +0.82 | +0.87 | +0.75 |
| 2020 to 2026 | +0.52 | +0.60 | +0.48 |
| All | +0.50 | +0.48 | +0.51 |

- **After the source's sample:** from 2008, the harness gives a Sharpe ratio of +0.65 against `SPY`'s +0.67. Before it, +0.84 against +0.67. These split figures don't subtract the bill rate. So the advantage over `SPY` was in the source's own sample, and it did not last.
- **Factors:** the alpha after the Fama–French five factors and momentum is −0.3% a year (standard error 0.6%).
- **Shared pool:** it doesn't qualify.

**A correction to the parent.** Its write-up counts 16 quarters with no call sold, and this thesis repeats that. A replay of its spec gives 17. The parent's own file now has a dated note.

## What it had to do without

- **Costs before 2008.** `roll_bps` is a mean of 2008 to 2026. Option spreads were wider in the 1990s, so the results to 2007 are too good for both the rule and `CBOE-BXMD`.
- **Live index values for the early years.** Cboe back-tested the values from before the index's launch.
- **A hedged short call.** Cboe's file has only the unhedged index. A rule on the option premium alone needs positions in single options (#482).
- **Realised variance from intraday prices.** The rule uses 21 daily closes of `SPY`.

## Literature

The two sources have their reviews in `docs/literature/`, so this draw opens no literature issue. No new source was read: this was an unattended run.
