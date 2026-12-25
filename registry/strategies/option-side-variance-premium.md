# Sell calls while options are dear, buy puts while they are cheap

Draw `draw-1225053916`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** It pays to sell calls on stocks while options are dear, and to buy puts on them while options are cheap.
- **Rule:** Each quarter, hold `CBOE-BXMD` while the VIX is above `SPY`'s realised volatility over 21 days, else `CBOE-PPUT`.
- **Result:** Sharpe +0.52 against +0.52 for the two bought and held from 1993 to 2026, with a drawdown of 49% against 45%; rejected.

## The claim

At the start of each quarter, compare the VIX with the volatility that `SPY` realised over the last 21 trading days. While the VIX is higher, options are dear: hold `CBOE-BXMD`, the S&P 500 with a one-month 30-delta call sold each month. Otherwise options are cheap: hold `CBOE-PPUT`, the S&P 500 with a one-month 95% put bought each month. This earns a higher net Sharpe ratio than the two held in equal shares, and a higher one than `CBOE-BXMD` alone, with a smaller maximum drawdown than either.

## What failed in the parent, and what this changes

`cboe-cndr-variance-premium` holds the copied iron condor while the VIX is above realised volatility, and bills otherwise. It was rejected, with a Sharpe ratio of +0.23 against the condor's +0.19. Three revisions kept the condor and changed only the gate: each month in place of each quarter, a higher threshold, and a VIX curve filter. All three were rejected. Two faults are common to the four:

- **The position earns too little.** The condor has almost no stock exposure, and its premium after the roll costs is small. In `iron-condor-when-options-dear`, the return over bills was no more than its small stock beta would earn. Yet the parent's main source, Bollerslev, Tauchen and Zhou (2009), reports that the signal predicts the return on stocks. The condor can't collect that.
- **The rule has only one side.** While options are cheap, the parent holds bills. If the signal tells dear from cheap, the cheap state is the time to buy options, not only to stop selling them.

So this revision keeps the signal, its window and its quarterly horizon, and changes only what is held in each state. Both positions carry stocks. The signal chooses the side of the option trade.

## The mechanism

- **While options are dear, sell them.** Investors who want protection or leverage pay more for index options than the options turn out to be worth. The seller of the call collects part of that. The same high premium goes with a high return on stocks over the next quarter in the source, and a 30-delta call leaves much of that return to the seller.
- **While options are cheap, buy them.** The VIX is below realised volatility when the market has just moved more than the option prices allow for. The source's regression gives a low return on stocks for the next quarter. The put bounds a month's loss near 5% plus its premium. It is then cheap against the moves that stocks have just made.
- **Who loses.** In the dear state, the buyers of calls lose. In the cheap state, the sellers of puts lose, because they were slow to raise their prices after a shock.

Against it:

- Realised volatility over 21 days keeps an old shock for a month. After a crash, the VIX often falls below it while stocks recover. Then the rule buys a put that isn't needed, though it keeps the rise in stocks.
- "Cheap" is relative. The put's price in dollars is high in those quarters, because the VIX is high too.
- The rule reads the signal once a quarter. A shock in the middle of the quarter finds it short of calls.

## The sources

- **Bollerslev, Tauchen and Zhou (2009)**, "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends on 2007-12-31, and the paper was published in 2009. It reports that implied less realised variance predicts S&P 500 returns, best at one quarter. The fitted return crosses zero a little above a premium of zero. I keep the parent's threshold of zero, and don't fit another. The review also warns that daily returns, which this rule uses, lose part of the signal.
- **Carr and Wu (2009)**, "Variance Risk Premiums". Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.
- **Israelov and Nielsen (2015)**, "Covered Calls Uncovered". Its review is `docs/literature/covered-calls-uncovered.md`. It splits a covered call into a stock premium and a short-volatility premium.

None of them tests this switch. The step from the signal to the side of the option trade is this draw's own.

**Hindsight.** Before this commit I read these results of other units in the registry:

- `covered-call-otm-when-options-dear` holds `CBOE-BXMD` on the same signal, and `SPY` alone while options are cheap. It is a candidate, with a Sharpe ratio of +0.56 against `SPY`'s +0.52.
- `sell-calls-uptrend-buy-puts-downtrend` switches between the same two tickers on the 12-month trend. `CBOE-BXMD` alone had a Sharpe ratio of +0.57 and `CBOE-PPUT` alone +0.44, and the switch added nothing.
- `jobless-claims-option-side-weekly` switches between them on jobless claims, and lost to the two held in equal shares.

So I know that the first leg does well on this signal, and that two other switches onto `CBOE-PPUT` failed. I don't know how `CBOE-PPUT` did in the quarters when options were cheap.

## What the dependency graph says

`SPY`, `CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no edge onto the two Cboe indices. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `SPY`. Benchmark: the two held in equal shares.
- Rebalance: quarterly, on daily bars, always 100% in one of the two.
- Signal: FRED's `VIXCLS`, as known then, over the standard deviation of `SPY`'s last 21 daily returns. Above `annual`, options are dear: all in `CBOE-BXMD`. Otherwise, all in `CBOE-PPUT`.
- Parameters: `window: 21` and `annual: 1587.45` (100 times the square root of 252) are the parent's. `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. None is tuned, and this draw will try no other value.
- Costs: the registry's roll cost and spread of each index. Both come from quotes since 2008, so they are too low for the years before.

## The result expected, and what refutes it

Expected: the rule sells calls for 80% to 90% of the time, as the parent held its condor for 85%. So it holds puts in only 15 to 25 quarters of about 135, and the test of the switch has little power. The Sharpe ratio is between 0.5 and 0.6. Most of that is the return on stocks, so a pass of the deflated Sharpe ratio alone doesn't support the thesis.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of the two held in equal shares.
- The Sharpe ratio is at or below that of `CBOE-BXMD` alone.
- The maximum drawdown is not smaller than that of both comparisons.
- In the quarters when options were cheap, `CBOE-PPUT` returned no more than `CBOE-BXMD` on average.

## The test

`uv run python scripts/backtest.py option-side-variance-premium`, on 2026-12-25. It ran on daily bars from 1993-04-02 to 2026-12-23 (8,486 periods), with the spreads and the monthly roll costs. It is the fifth trial of its family. No other rule or parameter was tried.

**A rerun without the last day.** My first runs ended on 2026-12-24, when the store had a close for `CBOE-PPUT` and none yet for `CBOE-BXMD`. The harness read that day as idle. The record is evaluated as of 2026-12-24 at 12:00 UTC, so it ends on the last day when both have a close. The rule and the verdict did not change. One check did: with the idle day, the random-choice check gave p = 0.001 and the pool check passed, and both were artefacts.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.931 over 5 trials, below the level of 0.95. Two other checks fail:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and tax, the monthly Sharpe ratio over the bills is 0.036 below the benchmark's (one-sided p 0.96).

After costs and before UK tax, on the same days:

| | The rule | The two in equal shares | `CBOE-BXMD` alone | `CBOE-PPUT` alone |
| --- | --- | --- | --- | --- |
| Total | +1,777.2% | +1,605.3% | +2,176.6% | +1,034.0% |
| Return a year | +9.1% | +8.8% | +9.7% | +7.5% |
| Volatility | 15.5% | 14.3% | 15.7% | 13.6% |
| Sharpe ratio | +0.525 | +0.516 | +0.565 | +0.421 |
| Max drawdown | −48.6% | −45.2% | −47.1% | −42.1% |

The first two columns are the record's. The last two hold one index throughout, in the harness's own simulator with the same costs. They are the comparisons that the thesis names, not trials.

**Did the thesis hold? No.** Three of its four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above the two in equal shares | Yes, +0.525 against +0.516, but the gap is not separated from zero |
| Sharpe ratio above `CBOE-BXMD` alone | **No**, +0.525 against +0.565 |
| Smaller maximum drawdown than both | **No**, 48.6% against 45.2% and 47.1% |
| While options were cheap, `CBOE-PPUT` returned more than `CBOE-BXMD` | **No**, a mean of +1.2% a quarter against +2.0% |

The harness adjusts its Sharpe ratios for autocorrelation. Without that, the rule's is +0.475 and the equal shares' +0.482, so even the first test depends on the method. In a circular block bootstrap with blocks of 21 days, the 95% interval of the gap is −0.08 to +0.07 against the equal shares, and −0.10 to +0.03 against `CBOE-BXMD`.

**The cheap state did not make puts pay.** The rule held `CBOE-PPUT` in 20 of 135 quarters. The put side beat the call side in 11 of the 20, but its mean gap was −0.8 percentage points (standard error 0.8). In the 115 quarters with dear options, the mean gap was −0.5 points (standard error 0.4). So the signal did not separate the quarters when puts pay from the others.

**The signal missed the crashes.** It is read once a quarter, and options were dear just before each fast fall:

| Quarter | Held | `CBOE-BXMD` | `CBOE-PPUT` |
| --- | --- | --- | --- |
| 2001 Q3 | `CBOE-BXMD` | −14.0% | −4.2% |
| 2008 Q4 | `CBOE-BXMD` | −21.1% | +0.2% |
| 2009 Q1 | `CBOE-PPUT` | −6.6% | −14.4% |
| 2020 Q1 | `CBOE-BXMD` | −20.9% | −0.0% |

In 2009 the rule bought puts after the shock and held them into the rebound: `CBOE-PPUT` trailed by 7.7 points in the first quarter and 6.4 in the second. That is why the drawdown is larger than either index's alone. The largest gain from the puts was 6.1 points, in 2022 Q3.

By span, the Sharpe ratio over the bills, with no adjustment for autocorrelation:

| Span | The rule | Equal shares | `CBOE-BXMD` | `CBOE-PPUT` |
| --- | --- | --- | --- | --- |
| To the end of 2007 | +0.54 | +0.45 | +0.58 | +0.25 |
| 2008 and 2009 | −0.35 | −0.12 | −0.04 | −0.26 |
| 2010 to 2019 | +0.82 | +0.79 | +0.75 | +0.81 |
| From 2020 | +0.47 | +0.54 | +0.48 | +0.61 |

**After the source.** The edge did not hold. Over the 4,772 periods after 2007, the harness's split gives a Sharpe ratio of +0.60 against the benchmark's +0.66, with a mean excess of −0.001% a period. Before that date it was +0.85 against +0.76. The split does not subtract the bills.

**What the revision fixed, and what it did not.** The position now earns a return: +9.1% a year against the parent's +3.8%. That is the return on stocks, with a market beta of 0.80. The alpha after the Fama–French five factors and momentum is −0.9% a year (standard error 0.7%). The record does not qualify for the shared pool. When the harness moves the rule's own choices to random dates, 80% of the random versions do at least as well (p = 0.80).

**The family's count.** The four condor units are rerun with this fifth trial. Their deflated Sharpe ratios fall a lot, because one trial that holds stocks also widens the spread of the family's Sharpe ratios. Each stays rejected.

**What I expected and what came.** The time in calls (85%) and the Sharpe ratio were in the expected ranges. The drawdown was not.

## What it had to do without

- **Costs before 2008.** The registry's roll costs come from quotes of 2008 to 2026. Spreads were wider before, so the results to 2007 are too good for both indices. The `wanted` entry would measure them. It would not change the thesis's result, because the rule already fails at today's costs.
- **Realised variance from intraday returns.** The source uses five-minute returns. The parent's `wanted` entries name that dataset.
- **Live index values for the early years.** Cboe back-tested the values from before each index's launch.

## Literature

Each source has a review in `docs/literature/`, so this draw opens no literature issue. This was an unattended run, and it read no new source.
