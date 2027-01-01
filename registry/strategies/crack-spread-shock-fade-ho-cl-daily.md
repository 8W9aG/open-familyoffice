# Fade a large one-day move in the heating oil crack spread for five days, daily

Draw `draw-0101032518`: a revise draw for a daily strategy in the futures market. It revises `crack-spread-fade-ho-cl-stocks-daily`, a rejected unit, as a new trial in the family of `crack-spread-fade-ho-cl-daily`. This thesis was written before any test.

## In brief

- **Claim:** a large one-day move of HO against CL partly reverses over the next five days, so fading it earns money.
- **Rule:** For five days after the HO–CL return gap passes ±2 standard deviations, hold the pair against the move; else bills.
- **Result:** Return -6.7% a year against bills' +1.8% from 2001 to 2026, Sharpe -0.93, with a drawdown of 83%; rejected.

## The claim

When `HO` beats or lags `CL` by an unusually large amount in one day, part of the gap closes over the next five days. So a position against the move, held for five days, earns money.

## What failed in the family

Both earlier units bet that the *level* of the margin falls back to its one-year mean. Both lost money:

- `crack-spread-fade-ho-cl-daily` faded every stretch past 1.5 standard deviations. It lost before costs too, because a margin can stay wide for months.
- `crack-spread-fade-ho-cl-stocks-daily` faded only the stretches that distillate stocks did not explain. It still lost, and on its longer rerun from 2003 it also failed the drawdown check.

Each position could stay open for 126 days or more, so the rule was short a scarce product for months and paid the roll. This revision drops the level. It fades a one-day shock, and it always leaves after five days. So a lasting shift in the margin costs it at most five days of each position. It drops the stocks gate too, because weekly stocks say little about a five-day move.

## The mechanism

The two legs have different traders and different liquidity. A hedger or a fund that must trade one leg at once moves its price against the other. Traders who supply liquidity need a return for taking the other side, and the price moves back as they close. The side that loses is the one that pays for speed.

The counter-argument: a large one-day move is often news, such as a refinery outage, and news should not reverse. `HO` and `CL` are also among the most liquid futures, so the reward for liquidity may be smaller than the cost of two legs in and out.

## The sources

- **Turquet, Bajgrowicz and Scaillet, "Mean Reversion Trading on the Naphtha Crack"**, Swiss Finance Institute Research Paper 24-101, dated 28 November 2024, later in *Energy Economics* 148 (2025). Only the abstract was read, because the article is behind a paywall. It studies the naphtha crack (naphtha against Brent) on daily data over 2014–2024. It says that the reversion is stronger, and not in proportion, after daily moves past a threshold, and that the tested strategies earn money on average after costs. It explains this by the differences in liquidity and in traders between the two legs. The abstract does not give the threshold, the exit or the last day of the data. So the spec gives `published: 2024-11-28` and no sample end.
- **The family's two write-ups**, whose failures are known. The parent's idea came from `docs/tickers/HO.md` (`data_through: 2026-12-07`), which read the whole history. So the choice of this pair carries that hindsight, also in the span after the paper's date.

The paper tests another product and another market, so this unit is a transfer of its idea, not a replication.

## What the dependency graph says

Section 4 of `docs/tickers/HO.md` and of `docs/tickers/CL.md` says that the latest build has no usable edge. The thesis uses no edge.

## The exact rule

- **Universe:** `HO` and `CL`, Yahoo's continuous front months, which the harness back-adjusts by ratio at each roll.
- **Shock:** the one-day return of `HO` less the one-day return of `CL`, as a z-score over the last 252 daily bars.
- **Signal:** the number of bars in the last 5 with a z-score above +2, less the number with one below −2.
- **Position:** when the signal is above 0, hold `CL` long and `HO` short in equal dollar halves. When it is below 0, hold the reverse. When it is 0, hold bills.
- **Rebalance:** daily, with a buffer of 0.25, so a held leg does not trade for small drifts.
- **Benchmark:** cash (the bill rate).

As in the earlier units, the score is (own price − `HO`'s price) / signal, with `side: long_short` and `top: 1`. The lines at 2 standard deviations and 5 days are round numbers, fixed before the test. They are not searched.

## The result expected, and what refutes it

- **Expected:** a small positive net Sharpe ratio against bills, with the pair held on a fifth to a third of days.
- **Refuted** if the net Sharpe ratio over bills is not above zero, or if the unit fails the deflated Sharpe ratio, which counts all three trials of the family. If the return before costs is above zero and the net one is not, the reversion exists but is too small to trade.

## The result

`scripts/backtest.py crack-spread-shock-fade-ho-cl-daily` ran on daily bars from 2001-09-20, the first day with a year of returns behind the z-score, to 2026-12-30: 6,352 periods. The pair was held on 18% of them, in 229 separate spells.

| | Net |
| --- | ---: |
| Return a year | −6.7% (bills +1.8%) |
| Sharpe ratio over bills | −0.93 |
| Largest loss | −83.1% |
| Costs, summed over the run | 147% of the book |
| Deflated Sharpe ratio | 0.000 (3 trials), against 0.95 |

**Verdict: rejected.** It failed the deflated Sharpe ratio, StepM, the excess after costs and the maximum drawdown. The in-market return over bills was −0.18% a period, and the exposure null put it at the 0.1th percentile (p = 1.00).

**Before costs.** The record keeps only net returns. Its mean excess over bills is −8.3% a year, and its recorded costs are about 5.8% a year. Adding them back leaves about −2.5% a year. So the fade lost money before costs too: after a large one-day move, the gap widened a little more on average. This estimate is not a trial and is not in the ledger.

**By period.** The mean excess over bills was −7.0% a year from 2001 to 2009 (Sharpe −0.88), −8.3% from 2010 to 2019 (−1.58), −0.9% in 2020 (−0.03) and −11.3% from 2021 to 2026 (−1.24). No span was above zero.

**Did the thesis hold?** No. The net Sharpe ratio is below zero, and the estimate before costs is too, so the thesis is refuted by its own test. The short exit did what it was meant to do: the pair was held on 18% of days, against 71% for the parent. But the shock itself did not reverse. This fits the counter-argument: a large move of one leg is mostly news, and these two futures are too liquid to pay much for supplying liquidity.

**After the source.** The paper is dated 28 November 2024. Over the 524 periods since, the Sharpe ratio was −1.62, and the mean excess was −0.08% a period, worse than before that date. The paper's finding for naphtha against Brent did not carry over to this pair. This doesn't test the paper itself, which studies another market, with a rule that this run could not read.

**The family.** Three trials have now faded this margin: its level, its level when stocks don't explain it, and its one-day shocks. All three lost. All three also lost before costs by the same rough estimate, which gives about −2% a year for `crack-spread-fade-ho-cl-stocks-daily` on its longer rerun from 2003. A fourth fade of the same two series is not worth a trial without single contracts.

## What it did without

- **Tradable contracts.** Both legs are Yahoo's continuous front months. At each roll, the harness removes the gap from the last close to the next open, so a real overnight move on that day is lost with it. Any roll that it dates wrongly still looks like a shock, which the rule then fades.
- **Quoted spreads.** The harness charges a spread estimated from daily ranges, about 0.30% of each dollar traded here with fees. A front-month `HO` or `CL` spread is about one tick, so the costs are too high (#1659). The result does not depend on it, because the estimate before costs is below zero too.
- **Settlement at one time.** The signal compares two daily closes from Yahoo. If the two closes are not from the same minute, part of a gap is only a difference in time. That would help a fade on paper, and it still lost.
- **The paper's rule.** Only the abstract was read, so the threshold and the exit here are this unit's own.

## Literature issues opened

- Issue #5179: Turquet, Bajgrowicz and Scaillet (2024), "Mean Reversion Trading on the Naphtha Crack".
