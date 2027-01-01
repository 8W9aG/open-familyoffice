# Fade a large one-day move in the heating oil crack spread for five days, daily

Draw `draw-0101032518`: a revise draw for a daily strategy in the futures market. It revises `crack-spread-fade-ho-cl-stocks-daily`, a rejected unit, as a new trial in the family of `crack-spread-fade-ho-cl-daily`. This thesis was written before any test.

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
