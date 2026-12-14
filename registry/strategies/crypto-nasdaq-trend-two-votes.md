# BTC and ETH with two trend votes, the Nasdaq-100's and the coin's own, checked monthly

Draw `draw-1213230436`: a revise draw for a monthly strategy in the crypto market, which drew `crypto-nasdaq-trend`. This unit is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** Giving half the share to the Nasdaq-100's trend and half to the coin's own trend beats the Nasdaq-100 gate alone.
- **Rule:** Each month, each of BTC-USD and ETH-USD gets a quarter of the book for each trend vote it has, else bills.
- **Result:** Sharpe +1.16 against 1/N's +0.98 from 2016 to 2026, with a drawdown of 69% against 89%; paper trade.

## The claim

`crypto-nasdaq-trend` holds BTC-USD and ETH-USD only while the Nasdaq-100 ETF (QQQ) closes above its 200-day mean. Its write-up found two failures. First, the gate held the coins through crypto's own 2018 crash, because QQQ stayed above its mean. Second, after Iyer's note (January 2022) it missed the coins' rebounds that began while QQQ was still below its mean, such as early 2023. So its mean excess over 1/N after the source was below 0.

One gate cannot fix both failures. An `and` with the coin's own trend fixes 2018 and misses more rebounds. An `or` catches the rebounds and holds through 2018 again. This revision gives each signal a vote of half the coin's share. At the start of each month, each coin gets half its equal share for each of these that is true: QQQ closes above its 200-day mean, and the coin closes above its own 200-day mean. Two votes give the full share, one vote gives half, and no vote gives bills.

The claim: the two votes keep the parent's lower drawdown, and lose less in rebounds that begin in crypto, so the Sharpe ratio is above both the parent's and 1/N's, and the mean excess over 1/N after the source's date is above 0.

## The mechanism

The two signals catch different falls. An equity downtrend marks a spell where holders that own both growth stocks and crypto cut risk across the book (Iyer 2022). A coin's own downtrend marks a fall that starts in crypto, such as the end of a speculative boom in 2018, or the collapse of a large venue or lender in 2022, which stocks don't see. Time-series momentum in crypto is documented (Liu and Tsyvinski 2021), so a coin's own trend at the start of a month forecasts part of the next month. With half the share on each vote, the book is half in when the signals disagree. So it is half in at the start of a rebound in crypto while stocks still fall, and half out at the start of a crash in crypto while stocks still rise. Those who lose to the rule are the holders who sell late in a long fall, and the buyers who catch a falling coin early.

## The sources

- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Published 11 January 2022, as the parent's thesis states it. It doesn't state its sample's last day, so the spec gives only the publication date, as the parent's does. The note doesn't test a trading rule.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies* (`docs/literature/crypto-risk-factors.md`). Their time-series momentum result supports the coin's own trend vote.
- Faber, M. (2013). A quantitative approach to tactical asset allocation. The 200-day (about 10-month) mean as a trend filter. Both votes use this one window, the parent's, so no window is searched.

## What the dependency graph says

This unit rests on no graph edge. The parent's QQQ gate came from Iyer's note, not from the graph, and this revision keeps that gate and adds the coin's own price. So the spec names no `edges`.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Yahoo's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month.
- Data: Yahoo Finance's daily close of QQQ, read only as a signal, as in the parent.
- Vote A: `QQQ close > mean(QQQ close, window)`, with `window: 200`, as in the parent.
- Vote B, for each coin: `price > mean(price, window)`, with the same `window: 200`, on the coin's own daily bars (200 calendar days, as crypto trades every day).
- Sizing: equal weights over both coins, so each coin's share is 1/2, long only, with no `when` gate. The `scale` is 1 − (1 − A)/2 − (1 − B)/2: 1 with two votes, 1/2 with one and 0 with none. So a coin's share is 1/2, 1/4 or 0, and the share not held is in bills. The parameters `one: 1` and `two: 2` only spell this formula.
- Family: `crypto-nasdaq-trend`.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a Sharpe ratio above the parent's +1.02 and 1/N's +0.97, a maximum drawdown smaller than the parent's −74.9%, because the coin's own vote halves the book early in 2018, and a mean excess over 1/N after 11 January 2022 above 0.

Refuted if the Sharpe ratio is at or below 1/N's, or the maximum drawdown isn't smaller than 1/N's, or the mean excess over 1/N after 11 January 2022 isn't above 0. It doesn't improve on the parent if its Sharpe ratio is at or below +1.02. A deflated Sharpe ratio below the harness's level, now over the two trials of the family, refutes it as a candidate.

## The result

The test: `scripts/backtest.py crypto-nasdaq-trend-two-votes`, on Yahoo's daily prices from 2016-03-02 to 2026-12-12 (3,938 periods), with idle cash at the three-month bill rate and UK tax. The run starts about seven months after the parent's, because each coin's own 200-day mean needs 200 bars of ETH-USD.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over the family's 2 trials. StepM doesn't reject zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000307 a period, so it isn't a paper trade.

| Metric | Two votes, net | Parent, net (rerun) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +65.7% | +60.4% | +54.0% |
| Sharpe ratio | 1.16 | 1.07 | 0.98 |
| Maximum drawdown | −69.2% | −74.9% | −88.7% |
| Sharpe after 11 January 2022 | 0.12 | 0.20 | 0.19 |

The book was in the market 85% of the time, with a mean gross exposure of 69% and a beta of 0.70 to the benchmark. Costs take 5% of the Sharpe ratio before costs, within Carver's limit of a third. Its exposure-matched null percentile is 0.80 (p = 0.21), so a random book with the same exposure does as well one time in five.

**The thesis failed on its own test.** Over the whole sample, the Sharpe ratio, +1.16, is above the parent's and 1/N's, and the maximum drawdown, −69.2%, is smaller than both. But after Iyer's note the Sharpe ratio is 0.12 against the benchmark's 0.19, and the mean excess over 1/N is −0.017% a period. That is the refutation condition, and it is worse than the parent's 0.20 in the same span.

What the daily record shows, year by year (net return of this unit, the parent and 1/N):

- 2018: −54%, −62% and −76%. The coin's own vote halved the book early in crypto's bust, as expected. But the worst drawdown still runs from 13 January 2018 to 4 March 2019, the same span as the parent's: half the book stayed in on QQQ's vote while the coins fell.
- 2022: −15%, −20% and −65%. Both rules were mostly out.
- 2023: +39%, +56% and +122%. The revision earned less than the parent in the rebound, not more. QQQ's trend turned up early in 2023, before the coins' own 200-day means did, so the coin's vote held the book at half when the parent was fully in. The parent's write-up guessed that it missed rebounds that began in crypto. The record shows the reverse: the slow leg in 2023 was the coins' own trend.
- 2024 to 2026: +55%, +80% and +80% in 2024, then losses in 2025 and 2026 near the parent's.

So the coin's own vote cut the 2018 fall, which is where the whole-sample gain comes from. After 2022 it only lagged the turns, and lowered the after-source Sharpe ratio further.

**After the source.** 1,796 periods come after 11 January 2022. Before it, the Sharpe ratio is 1.77 against the benchmark's 1.68. As for the parent, the edge is from before the note, when the crypto-equity link was weakest.

**The family's rerun.** With two trials, the parent's StepM no longer rejects zero alpha, and its rerun on data to 12 December 2026 gives a Sharpe ratio of +1.07. Its verdict stays candidate.

## What it did without

- No source tests the two votes together. The half-and-half split and the shared 200-day window were set before the test and not searched.
- Both coins are survivors, with Yahoo's prices and a spread estimated from daily ranges.
- QQQ's close is read on the coins' bars, so at weekends the gate reads Friday's close, as in the parent.
- The sample has about 11 years, with one long equity downtrend (2022) and one long crypto bust (2018). Each decides much of one vote's value.

The `wanted` entry in the spec asks for quoted exchange spreads. Costs are small here, so they would change the result little.

## Literature issues

- Iyer (2022): #1593, already open.
- Faber (2007, 2013): #1185, already open.
- Liu and Tsyvinski (2021): covered by `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0035 a period, and its mean excess is −0.000308 a period, so that check now passes. StepM also passes on the rerun, with one more day of data and its family member run again; it failed before by a small margin. The verdict moves from "candidate" to "paper trade".
