# Covered calls on the S&P 500 only while options are dear

Draw `draw-1224065054`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling calls on the S&P 500 pays only while options price in more volatility than stocks have just had.
- **Rule:** Each quarter, hold the covered call while the VIX is above SPY's realised volatility over 21 days, else SPY alone.
- **Result:** Sharpe +0.46 against SPY's +0.53 from 2002 to 2026, with a drawdown of 44% against 55%; candidate.

## The claim

At the start of each quarter, hold `CBOE-BXM` (the S&P 500 with a one-month at-the-money call sold against it each month) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold `SPY` with no call sold otherwise. From 1993, this earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXM` bought and held.

## The mechanism

The holder of a covered call owns stocks and sells insurance on them. The buyer of the call pays a premium that is, on average, more than the call is worth, because the volatility that options price in is above the volatility that follows. That is the variance risk premium. Those who buy options for protection or for leverage lose to the seller.

The premium isn't the same at all times:

- **When the VIX is above realised volatility,** the seller is paid more than the recent moves cost. The rule sells the call.
- **When the VIX is below realised volatility,** the market has just moved more than the call's price allows for. The seller is paid too little. The call also caps the gain if stocks rebound, while the holder keeps nearly all of a further fall. The rule keeps the stocks and sells no call.

The rule is always in stocks. So a gain over `CBOE-BXM` comes from the choice of when to sell the call, and not from leaving the stock market. This is the difference from `vwehx-variance-premium`, which reads the same signal but moves from high-yield bonds to bills.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends in December 2007, and the paper was published online on 12 February 2009. It reports that the premium predicts stock returns best over one quarter.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Its review is `docs/literature/covered-calls-uncovered.md`. It splits the covered call into stocks, short volatility and equity timing. Short volatility earned a Sharpe ratio of 0.98 from 1996 to 2014, before costs. Equity timing added risk with almost no return.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.

None of them tests this switch. The first source also counts against part of the claim: it finds that a low premium comes before low stock returns, and the rule holds more stock exposure then. The thesis is that the call is underpriced at those times, not that stocks do well.

**Hindsight.** I read the write-up of `vwehx-variance-premium` before I wrote this. It lists the quarters in which the VIX was below realised volatility. It says that high yield rebounded in the second quarters of 2009 and 2020 and the first quarter of 2019, and fell in the last quarter of 2008 and in 2022. I know that stocks did the same. So no span is fully out of sample, and the 2009, 2019 and 2020 rebounds favour this rule in a way that I could foresee.

## What the dependency graph says

`SPY` and `CBOE-BXM` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold no edge onto either one. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: `SPY` bought and held.
- Read without trading: FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(ticker(SPY), window)) > $annual`. When it is true, all in `CBOE-BXM`. When it is false, all in `SPY`.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252, which puts a daily standard deviation in the VIX's units. `one: 1` tells the two tickers apart in the grammar. None is tuned, and this draw will try no other value.
- The switch is at zero premium, as in `vwehx-variance-premium`. The review of the first source gives a fitted line that crosses zero elsewhere, but that value was fitted on 1990 to 2007.

## The result expected, and what refutes it

Expected: the rule sells the call for 80% to 90% of the time, and leaves about 17 times. Its volatility is well below that of `SPY`. Its return is below that of `SPY`, because a covered call gives up part of each strong rise. So the check on the mean excess return over `SPY` will probably fail, even if the thesis holds.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXM` bought and held on the same days.
- In the quarters with no call sold, `SPY` returned no more than `CBOE-BXM` on average.

## The test

`uv run python scripts/backtest.py covered-call-when-options-dear`, on 2026-12-24. It ran on daily bars from 2002-04-02 to 2026-12-23 (6,224 periods), with costs, the monthly roll cost and UK tax. It is one trial, and the only one of its family.

**It starts in 2002, not in 1993 as the thesis says.** The daily file of `CBOE-BXM` starts on 2002-03-22. I did not check that before I wrote the claim.

**I fixed the spec after its first run.** The thesis has one signal, and the rule is always in stocks. In the first run it held bills for four quarters. The first of them was the warm-up: the covered call had too few bars of its own for a 21-day window. The other three came from two clocks. Cboe's bars are stamped at 00:00 UTC and `SPY`'s at 04:00 or 05:00 UTC, so `ticker(SPY)` gave each ticker a realised volatility from a different day. When the two days gave different answers, both halves of the condition could be false, or both true. The fixed spec reads `series(yahoo-finance.SPY, Close)`, which counts `SPY`'s own bars for both tickers. No parameter changed. The first run had a Sharpe ratio of +0.49, a drawdown of 41.6% and the same verdict, so the fix did not help the result.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio passes, at 0.989 over 1 trial against the level of 0.95. It tests against zero and not against `SPY`. Two checks fail, and they keep it from `paper trade`:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over `SPY` after costs and tax fails. The rule's monthly Sharpe ratio is 0.068 below `SPY`'s (one-sided p = 0.99), and its mean excess is −0.018% a period.

The last column is a reference that I ran once in the same harness, with the same costs and tax. It isn't a unit of the registry.

| | The rule, net | SPY bought and held | CBOE-BXM bought and held |
| --- | --- | --- | --- |
| Total | +445.7% | +835.4% | +308.1% |
| Return a year | +7.1% | +9.5% | +5.9% |
| Volatility | 15.6% | 18.9% | 13.7% |
| Sharpe ratio | +0.46 | +0.53 | +0.42 |
| Max drawdown | −44.0% | −55.4% | −40.3% |

- **Exposure:** it sold no call in 16 of 99 quarters, 16% of the time. That is inside the expected 10% to 20%.
- **Factors:** the alpha after the Fama–French five factors and momentum is −1.3% a year (standard error 1.0%).
- **After the source's sample:** from 2008, the harness gives a Sharpe ratio of +0.58 against `SPY`'s +0.67. Before it, +0.67 against +0.46. These split figures don't subtract the bill rate.
- **Shared pool:** it doesn't qualify.

**By span.** These are my own computations from the records' daily returns, over bills. Their Sharpe ratios are daily ones times √252, so their level differs from the table above. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, SPY | Sharpe, CBOE-BXM |
| --- | --- | --- | --- |
| 2002 to 2007 | +0.38 | +0.26 | +0.38 |
| 2008 to 2009 | 0.00 | −0.18 | −0.12 |
| 2010 to 2019 | +0.77 | +0.87 | +0.62 |
| 2020 to 2026 | +0.38 | +0.60 | +0.36 |
| All | +0.40 | +0.48 | +0.35 |

**The quarters with no call sold.** `SPY` beat the covered call in 13 of the 16, by 2.5 points a quarter on average (standard error 1.1). In the other 83 quarters it beat the covered call by 0.7 points (standard error 0.4).

- The difference between the two, 1.8 points, is about 1.5 standard errors. So the signal's choice of quarters is not clearly better than chance.
- One quarter made much of it: 15.1 points in the second quarter of 2020. Without that quarter and the second quarter of 2009, the average is 1.5 points. I knew of both rebounds before the test.
- `SPY` rose 3.5% on average in these 16 quarters. So part of the gain is more stock exposure in a rising market, and not a call that was sold too cheaply.

**Did the thesis hold?** No. One of the four refutation clauses is met: the net Sharpe ratio is below `SPY`'s. The other three pass. The drawdown is smaller than `SPY`'s, the Sharpe ratio is above that of the covered call bought and held, and `SPY` beat the covered call when no call was sold.

- **The switch helped the covered call a little.** It did not make it better than stocks alone. The covered call lagged `SPY` in the 83 quarters when options were dear too, so a positive premium was not enough to pay for the upside given up.
- **The smaller drawdown comes from a lower beta,** 0.77 to `SPY`. A holder who puts part of the money in bills gets that as well.

**This doesn't contradict the sources.** Israelov and Nielsen find the premium in the part of the covered call that is hedged against stocks each day. `CBOE-BXM` has no hedge, so its equity timing hides that part.

## What it had to do without

- **Prices before 2002.** The sample misses the 1990s and has four large falls: 2002, 2008, 2020 and 2022.
- **A roll cost for each month.** `roll_bps` is a mean of 2008 to 2026, so it is too low in a crisis.
- **A hedged short call.** Cboe's file has only the unhedged index. A rule on the option premium alone needs positions in single options (#482).
- **Realised variance from intraday prices.** The rule uses 21 daily closes of `SPY`. In five of the 99 quarters, reading realised volatility one day earlier would have changed the signal.

## Literature

The three sources have their reviews in `docs/literature/`, so this draw opens no literature issue. Issue #4025 will test the first source's own claim on `SPY`.

**Note, 2026-12-24 (`draw-1224113924`): the family now has two trials.** `covered-call-otm-when-options-dear` sells a 30-delta call in place of the call at the money, and names this family. It is a candidate too, and its switch did not beat the 30-delta covered call held all the time. The rerun gives this unit a deflated Sharpe ratio of 0.985 over 2 trials, against 0.989 over 1 trial. Its returns and its verdict, candidate, did not change.

**Correction, 2026-12-24.** The text above counts 16 quarters with no call sold. A replay of the same spec gives 17 of 99: the count left out the second quarter of 2022. In the 17, `SPY` beat the covered call 13 times, by 2.1 points a quarter on average (standard error 1.2), and not by 2.5. In the other 82, it beat the covered call by 0.8 points (standard error 0.4). The difference is 1.3 points, about one standard error, so the signal looks weaker than the text says. No figure in the record changes.
