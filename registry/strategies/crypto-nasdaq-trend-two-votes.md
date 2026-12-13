# BTC and ETH with two trend votes, the Nasdaq-100's and the coin's own, checked monthly

Draw `draw-1213230436`: a revise draw for a monthly strategy in the crypto market, which drew `crypto-nasdaq-trend`. This unit is a new trial in that unit's family. This thesis was written before any test.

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
