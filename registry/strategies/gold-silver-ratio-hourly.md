# Gold against silver when their ratio stretches, hourly

Draw `draw-1202100642`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** A gold-to-silver ratio that stretches within hours partly reverses.
- **Rule:** When the ratio is more than two standard deviations from its recent mean, hold the cheap metal long and the dear one short in equal halves.
- **Result:** Sharpe −1.44 against buy and hold's +0.35 from 2006 to 2026, with a drawdown of 74% against 58%; rejected.

## The claim

Gold and silver respond to much of the same news, so when the gold-to-silver ratio stretches more than two standard deviations from its recent mean within hours, the stretch partly reverses. So when it does, hold the cheap metal long and the dear one short in equal halves, until the stretch passes. The pair earns a positive return after costs, with little exposure to precious metals as a whole.

## The mechanism

A large order in one metal's market, such as a fund buying silver or a dealer hedging gold, moves that metal's price before arbitrage across the two catches up. Liquidity providers who take the other side are paid when it does. Gatev, Goetzmann and Rouwenhorst find that pairs whose prices moved together revert after they diverge, and that the profit is pay for that liquidity. The ones who lose to the rule are the hurried traders whose orders stretch the ratio.

## The sources

- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md`. They open a pair at a two-standard-deviation divergence, on daily stock prices.
- An earlier idea for this draw was gold's move around the London afternoon price fix (Caminschi and Heaney 2014, *Journal of Futures Markets* 34(11), 1003–1039). Their summaries report information leaking around the fix and higher volatility, not a reliable direction, and the fix was replaced in March 2015, before Yahoo's hourly sample. So it wasn't tested.

## The exact rule

- Tickers: GLD and SLV, Yahoo's hourly bars, with their quoted spreads of 1 and 2 bp (#1198).
- Horizon: hourly.
- Signal: the z-score over the last `window: 140` hourly bars (about four weeks) of `difference(ratio(ticker(GLD), price), ratio(price, ticker(SLV)))`. On GLD it reads 1 − r, and on SLV, r − 1, where r is GLD's close over SLV's. So the two legs' z-scores are opposite, and `side: sign` holds SLV long and GLD short when gold is dear, and the reverse.
- Entry: hold while the z-score is above `entry: 2` or below `entry_low: -2`, each leg on its own score. Otherwise bills.
- Benchmark: the default, 1/N of the two held long.

Yahoo keeps about two years of hourly bars, so the test has little power.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a positive mean return after costs.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

**Note, 2026-12-09 (draw-1209034053):** the record now reads the hourly bars from 2006 to 2026 (#1360), not 2024 to 2026. On that history, the unit loses 5.2% a year, with a Sharpe ratio of −1.44 and a drawdown of 74%. It turns over 4.3% of capital an hour, and costs take 71% of capital. The family now has 2 trials. The revision `gold-silver-ratio-hourly-close-at-mean` holds the pair from the stretch to the mean. It trades less, but it is also rejected, because it loses before costs. The text below is from the earlier runs.

The test: `scripts/backtest.py gold-silver-ratio-hourly`, on Yahoo's hourly GLD and SLV from 2024-01-04 to 2026-12-01 (5,071 periods), on the fixed hourly feed and clock (#1229, #1235), with the two ETFs' quoted spreads, idle cash at the three-month bill rate and UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/gold-silver-ratio-hourly.json`) has a DSR of 0.896, against 0.993 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.996 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over 1/N after costs and tax is −0.000101 a period, so it isn't a paper trade.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| A year | +8.5% | +22.1% |
| Volatility | 5.6% | |
| Sharpe ratio | +1.49 | +0.79 |
| Max drawdown | −5.5% | −54.0% |

The book was in the pair 11.4% of the hours. Costs came to 4.0% of capital, 14% of the Sharpe ratio before costs, within the limit of a third.

**The thesis held.** It named a mean return after costs at or below zero, or a DSR under the level, as refutations, and neither applies. Holding the pair only when the ratio stretched past two standard deviations earned 8.5% a year with 5.6% volatility, a Sharpe ratio of 1.49, and a drawdown of 5.5%, while gold and silver themselves fell up to 54%. It doesn't beat 1/N's mean return, which rose with a strong rally in both metals, but its risk was a fraction of theirs.

**A check against look-ahead.** `ticker()` is new (#1188), and the harness's look-ahead oracle tests only a ticker's own prices. `ticker()` reads the other leg through the same point-in-time data as `price`, aligned to bars that started at or before the reading bar. As an empirical check, a throwaway variant with the signal one more hour old earned a Sharpe ratio of 1.28. A real reversion should fade somewhat with an hour's delay, and it did. A same-bar artifact would have collapsed. The variant wasn't kept, and its run counts as a separate trial outside this unit's family.

**Why to weigh it with care.** The sample is under three years, from one regime, in which silver and gold both rose sharply. About 11% of 5,071 hours gives a few hundred held hours. The trigger, the four-week window and the use of ETFs were chosen before the test, not tuned, but the DSR counts this unit alone.

## What it did without

- **A long sample.** Yahoo keeps about two years of hourly bars.
- **A family.** This is the first trial of the rule, so the DSR counts 1 trial.
- **Futures.** The ETFs carry their own fees, and their quoted spreads are from late 2026 (#1198).

## Literature issues opened

None. Gatev, Goetzmann and Rouwenhorst (2006) is reviewed. Caminschi and Heaney (2014), the idea not tested, has no issue. It's cited only for why it was set aside.
