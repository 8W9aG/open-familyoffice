# Weekly reversal, pair by pair, across seven major currency pairs

Draw `draw-1210205026`: strategies, explore, FX, weekly. The draw suggested USDCHF, USDCAD, GBPUSD, USDJPY and NZDUSD and the `yahoo-finance` dataset.

## The claim

A major dollar pair that moved one way over the last week moves part of the way back over the next week. So a book that holds each pair against its own last-week move earns a return above bills.

## The mechanism

Lehmann (1990, `docs/literature/weekly-reversal-lehmann.md`) finds that US stocks that fell most in one week rise the next week, and that stocks that rose most fall. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) split a contrarian's profit in two. One part comes from each asset's own negative autocorrelation, which is overreaction. The other part comes from cross-autocorrelation, which is a lead and lag between assets. About half of the weekly stock profit is the own part.

This unit tests only the own part, in currencies. It holds each pair against its own move, so a positive return needs a negative weekly autocorrelation in that pair. The story for that is liquidity provision: a dealer or an investor who absorbs a large week of one-sided flow, such as a hedge or a repatriation, is paid when the flow stops and the price comes back. The loser is the impatient trader who moves the price. The papers are about stocks, so applying the mechanism to currencies is my step, not theirs.

There is a strong reason to expect the opposite. Currency trends are well documented (`docs/literature/currency-momentum.md`, `docs/literature/time-series-momentum.md`), and this registry's `fx-majors-tsmom` holds the same seven pairs on their 252-bar trend. If major-pair returns have small positive autocorrelation at short horizons, this book loses. This unit is the short-horizon opposite of that trend book.

## Sources

- **Lehmann (1990),** "Fads, Martingales, and Market Efficiency", *Quarterly Journal of Economics* 105(1). Its sample is weekly US stock returns from 1962 to 1986, so its sample end is 1986-12-31, as `sp100-weekly-reversal` gives it. It was published in 1990. The harness splits the backtest at the sample end.
- **Lo and MacKinlay (1990),** *Review of Financial Studies* 3(2), for the split of contrarian profit into its own and cross parts.

Both are already reviewed in `docs/literature/`, so this unit opens no literature issue for them.

## What the dependency graph says

Nothing direct. `docs/tickers/` has no page for any of the seven pairs, and `registry/graphs/all.json` lists the Yahoo pairs as members but commits no edges. The rule reads only each pair's own price. It rests on the papers above, not on a graph edge, so the spec has no `edges`.

## The exact rule

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, from Yahoo Finance. Each held pair earns or pays its short-rate gap as carry (#1081).
- Each week: for each pair, let `r` be its return over its last 5 daily bars. The score is `0 − r`.
- Hold each pair long when its score is positive (it fell last week) and short when its score is negative (it rose last week), in equal shares across the seven pairs (`side: sign`, `weights: equal`).
- The rule acts pair by pair, so it gives the same position whichever way a pair is quoted. A cross-sectional sort, as in Lehmann, would mix pairs quoted with the dollar first and last, so this unit doesn't sort.
- Parameters: `lookback: 5`. This is the only value tried. It is one trading week, as in Lehmann.
- The benchmark is cash, because the book has no fixed net exposure to the dollar.

## The result expected, and what refutes it

I expect a Sharpe ratio near zero before costs and below zero after them. Major pairs are close to a random walk at weekly horizons, and the book turns over about half its positions each week. The thesis holds if the harness gives a Sharpe ratio above bills with a verdict better than `rejected`. A Sharpe ratio at or below zero, or a `rejected` verdict, refutes it.
