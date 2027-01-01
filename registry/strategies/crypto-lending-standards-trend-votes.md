# BTC and ETH with two votes, banks' lending standards and the coin's own trend, each quarter

Draw `draw-0101142941`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-lending-standards`. This unit is the second trial of that unit's family. This thesis is committed before any test.

## What failed in the unit that this revises

`crypto-lending-standards` holds `BTC-USD` and `ETH-USD` while the net share of US banks that tighten their business-loan standards (FRED `DRTSCILM`) is lower than in the survey before, and bills otherwise. Its Sharpe ratio was +0.76 against 1/N's +1.02, and its maximum drawdown was 89%, the same as 1/N's. Its write-up found two failures:

1. **It held through falls that started in crypto.** Banks eased through 2018, so the gate was open all year while the coins fell. That gave the worst drawdown. It was open again in three of the four quarters from 2025Q4, and lost money in each.
2. **It missed rebounds that started in crypto.** The survey is about two months old at the start of a quarter. The gate was closed in 2020Q4 and through 2023, when banks still tightened and the coins rose.

Both failures have one cause: the survey can't see a turn that starts in crypto.

## The claim

Each signal gets a vote of half the coin's share. At the start of each quarter, each coin gets half its equal share if banks' net tightening fell since the survey before, and the other half if the coin closes above its own 200-day mean. Bills hold the rest. The claim is that the two votes earn a higher Sharpe ratio than the survey gate alone and than 1/N, with a smaller drawdown than both.

One gate can't repair both failures. With `and`, the rule leaves in 2018 but misses more rebounds. With `or`, it catches the rebounds but holds through 2018 again. Votes give half the share when the two disagree.

## The mechanism

- **The survey vote.** Lown and Morgan (2006) find that lending standards lead business loans and output. When banks stop tightening, investors can finance more risk. This vote is the parent's, unchanged.
- **The trend vote.** Crypto has no cash flows to anchor its price, and news about its adoption and its own lenders spreads slowly. So a fall or a rise that starts inside crypto tends to go on. Liu and Tsyvinski find time-series momentum in cryptocurrencies, and Moskowitz, Ooi and Pedersen (2012) find it in 58 futures markets.

The losers are holders who sell late in a long fall, and buyers who return only when credit and prices have both recovered.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. The project has read its abstract only. It says nothing on crypto.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. Their momentum is over one to four weeks, far shorter than a quarter, so it supports the mechanism and not this horizon.
- Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`). Their sample ends in 2009 and holds no crypto.

No source tests this rule or either vote on crypto at a quarterly horizon. As for the parent, the spec gets no `source`: a split at 2009 or 2012 would call every bar out of sample, though the rule was chosen with crypto's history known.

## What the dependency graph says

The latest build has no usable edge for `DRTSCILM` (`docs/tickers/DRTSCILM.md`, section 4) or for `BTC-USD` (`docs/tickers/BTC-USD.md`, section 4). `ETH-USD` has no report. So this thesis uses no edge, and the spec names none.

## What was known before the test

This isn't a blind test. The revision was chosen from the parent's losses by quarter, so it repairs years already seen. Two earlier units gave a coin's 200-day mean a half vote beside another signal: `crypto-nasdaq-trend-two-votes` (Sharpe +1.15, monthly) and `crypto-baa-trend-votes` (+1.15, weekly). Both beat 1/N over the whole sample, and much of that came from 2018. So a trend vote is known to help in this sample, and the deflated Sharpe ratio, which counts only this family's two trials, understates the search. The useful question is whether the survey vote adds anything to the trend vote.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`.
- Dataset: `fred` / `DRTSCILM`, read as it was public at each bar.
- Horizon: `quarterly`. The rule acts at the start of each calendar quarter.
- Survey vote: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`, the parent's.
- Trend vote, for each coin: `price > mean(price, window)`, with `window: 200` daily bars, the value that both earlier vote units use. Neither parameter is swept.
- Sizing: equal weights, long only. The `scale` is 1 − (1 − survey)/2 − (1 − trend)/2. So each coin holds 1/2, 1/4 or none of the book, and bills hold the rest.
- Family: `crypto-lending-standards`.
- Benchmark: the default, 1/N of the two coins.

## The result expected, and what refutes it

Expected: a net Sharpe ratio near +1.1, and a maximum drawdown near 75%.

The thesis is refuted if any of these holds:

- The net Sharpe ratio is at or below 1/N's, or at or below the parent's on its rerun.
- The maximum drawdown isn't smaller than 1/N's.
- The survey vote adds nothing: the Sharpe ratio is at or below that of the trend vote alone at the same dates. This is computed beside the harness from the stored closes, as a diagnostic, and it isn't a new unit.
