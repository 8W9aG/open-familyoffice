# Gold against silver from a stretch of their ratio to its return to the mean, hourly

Draw `draw-1209034053`: a revise draw of `gold-silver-ratio-hourly`, an hourly strategy in the commodities market. This thesis was written before any test of this rule.

## In brief

- **Claim:** A gold-to-silver ratio that stretches two standard deviations returns to its mean, so a pair held from the stretch to the mean earns more than bills.
- **Rule:** Hold the cheap metal of GLD and SLV long and the dear one short from a stretch of two standard deviations until the ratio is back at its mean.
- **Result:** Sharpe −0.67 against buy and hold's +0.34 from 2006 to 2026, with a drawdown of 67% against 58%; rejected.

## The claim

When the gold-to-silver ratio stretches more than two standard deviations from its recent mean, it returns most of the way to that mean over the next days. So open the pair at the stretch and keep it until the ratio is back at its mean. That earns more from each trade than the earlier rule did, and it trades much less often. The pair earns more than bills after costs.

## What failed in the unit that it revises

`gold-silver-ratio-hourly` holds the pair only while the ratio is more than two standard deviations out. Its first test, on 2024 to 2026, looked good. Its record now reads 20 years of hourly bars, from 2006 to 2026 (#1360), and there it fails:

- It lost 5.2% a year, with a Sharpe ratio of −1.44 and a drawdown of 74%.
- It was in the pair 15% of the hours, and it turned over 4.3% of capital an hour, about 75 times its capital a year.
- Costs took 743% of the Sharpe ratio before costs. So the rule earned a little before costs, and the costs were many times larger.

The fault is in the exit. The rule opens and closes at the same line. A ratio that moves around two standard deviations opens and closes the pair again and again, and each time it pays both legs' spreads. It also leaves as soon as the ratio comes back inside the line, so it gives up most of the reversal that it is paid for.

Gatev, Goetzmann and Rouwenhorst don't close there. They open at two standard deviations, and close at the next crossing of the two prices. This revision does the same: it opens at the stretch and closes at the mean.

## The mechanism

The mechanism is the same as in the unit that it revises. A large order in one metal moves its price against the other's, and traders who take the other side are paid when the ratio comes back. The losers are the hurried traders whose orders stretch the ratio. If that pressure fades over days and not in one hour, most of the pay is between the line and the mean. The earlier rule wasn't in the market for that part.

The risk is also the same. A stretch that comes from news about silver or gold alone has no reason to reverse, and this rule stays in it for longer.

## The sources

- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md` from the NBER working paper of 1999, whose sample ends in 1997. They open a pair at a divergence of two standard deviations, and close it at the next crossing or at the end of the trading period. They use daily prices of stocks, not metals and not hours.

The failure above was seen on the same data that this rule is tested on. So this is a second trial in the family, and its deflated Sharpe ratio counts both.

## The exact rule

- Tickers: GLD and SLV, hourly bars.
- Signal: the z-score over the last `window: 140` hourly bars (about four weeks) of the gold-to-silver ratio, with opposite signs on the two legs. This is the signal of the unit that it revises.
- Open: when the z-score is more than `open: 2` from 0, hold the cheap metal long and the dear one short, in equal halves.
- Close: when the z-score reaches `close: 0` or changes sign.
- Time limit: close when the last bar past the opening line is `hold: 140` or more bars ago. So a stretch that neither grows nor reverses is dropped after about four weeks.
- Otherwise bills.
- Benchmark: the default, the two held long.

No parameter is fitted. The window and the opening line are the earlier unit's. The closing line is the source's. The time limit is the signal's own window.

The grammar can't say this yet, because a rule has no memory of whether the pair is open. So a new operator, `band(of, open, close, window)`, lands first in its own PR. It finds the state from past bars alone.

## The result expected, and what refutes it

Expected: turnover is less than half of the earlier unit's 4.3% an hour. The mean return over bills before costs is positive, and it is still positive after costs.

Refuted if the mean return over bills after costs is at or below zero, or if the deflated Sharpe ratio is below the harness's level of 0.95. If the loss is there before costs too, then the stretch doesn't reverse, and no change to the exit can repair the rule.

## The result

The test: `scripts/backtest.py gold-silver-ratio-hourly-close-at-mean --family`, on the hourly GLD and SLV bars from 2006-05-30 to 2026-12-08 (36,135 periods). The ETFs' quoted spreads apply from 2024, and before that the harness estimates the spreads from the bars' ranges. Idle cash earns the three-month bill rate. The rule runs on the new `band` operator (#2334).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha. The mean excess over buy and hold after costs is −0.000078 a period.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| A year | −4.4% | +7.2% | +6.1% |
| Volatility | 8.7% | 23.2% | |
| Sharpe ratio | −0.67 | +0.34 | +0.30 |
| Max drawdown | −67.3% | −58.3% | −60.8% |

Beside the unit that it revises, on the same bars:

| | This unit | `gold-silver-ratio-hourly` |
| --- | --- | --- |
| Time in the pair | 61% | 15% |
| Turnover, an hour | 1.6% | 4.3% |
| Costs, a share of capital | 52% | 71% |
| Return a year | −4.4% | −5.2% |
| Sharpe ratio | −0.67 | −1.44 |

The return over bills, after costs, in three spans. Each figure is the mean excess over bills an hour, times 1,764 hours:

| Span | This unit | `gold-silver-ratio-hourly` |
| --- | --- | --- |
| 2006 to 2014 | −7.7% | −9.8% |
| 2015 to 2023 | −4.2% | −7.5% |
| 2024 to 2026, with quoted spreads | −5.5% | +3.0% |

**The thesis didn't hold.** The rule traded as expected. Turnover fell to 36% of the earlier unit's, and costs fell from 3.4% to 2.5% of capital a year. But the harness reports that the return before costs isn't positive. A rough sum agrees: before costs, the unit earned about 3.3% a year less than bills. So the second refutation applies. The ratio didn't return to its mean often enough to pay for the time in the pair. A stretch of two standard deviations in an hourly ratio of two ETFs isn't a reliable reversal on these 20 years. A better exit can't repair this rule.

In 2024 to 2026, the only span with quoted spreads, the earlier unit gained and this one lost.

**After the source.** The whole run is after Gatev, Goetzmann and Rouwenhorst's sample end, 1997. After it, the Sharpe ratio is −0.47 against the benchmark's +0.42.

## What it did without

- **Quoted spreads before 2024.** The range estimates are larger than GLD's 1 bp and SLV's 2 bp. They don't explain the result, because the loss is there before costs.
- **Futures.** Gold and silver futures trade through more hours than the ETFs. The ETFs' bars stop overnight, and a stretch that opens at night is seen only at the next session.
- **A formation step.** Gatev, Goetzmann and Rouwenhorst choose the pairs whose prices moved together in a formation year. This rule keeps gold and silver always, also in years when the two moved apart.

## Literature issues opened

None. Gatev, Goetzmann and Rouwenhorst (2006) is reviewed in `docs/literature/pairs-trading.md`.
