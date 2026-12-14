# IEF while it hedges stocks

Draw `draw-1214091528`: an explore draw for a quarterly strategy in the bonds market. The draw suggested VWEHX, AGG, IEF, HYG and TLT, with Yahoo Finance prices. This thesis was written before any test.

## The claim

Hold IEF (the 7–10 year Treasury fund) only while its daily returns have moved against SPY's over the last year, and hold bills otherwise. When the stock–bond correlation is negative, the shocks that move bond yields are mostly growth shocks, and IEF is a hedge. When the correlation is positive, the shocks are mostly inflation and rate shocks, which push stocks and bonds down together. Inflation is persistent, so a positive correlation marks a time when yields tend to keep rising. The rule should then earn a higher Sharpe ratio than IEF bought and held, with a smaller drawdown.

## The mechanism

A bond's price falls when its yield rises. Yields rise on two kinds of news. Good growth news raises real yields and lifts stocks, so bonds and stocks move apart. Inflation news, or a tighter central bank, raises nominal yields and lowers stocks, so they move together. The sign of the correlation over a year tells which kind of news has been in charge. Inflation and the policy that answers it change slowly, so the kind of news in charge in one year is likely also in charge in the next quarter. In a regime of inflation news, duration loses.

The traders who lose to the rule are the holders who keep a fixed share of bonds as a hedge of their stocks, such as 60/40 funds and target-date funds. They keep duration when it no longer hedges, and they take the loss when yields keep rising.

There is a competing view, which this test can also refute. If bonds are a hedge, investors pay for them, so the term premium is low and expected bond returns are low. In that view, a positive correlation earns a higher term premium, and the rule holds IEF at the wrong times. A result below IEF's own would favour that view.

## The sources

- This thesis does not take its rule from one paper. The idea that the sign of the stock–bond correlation tracks inflation news against growth news is common in the literature on the term premium. No page in `docs/literature/` gives it, and this unattended run does not read external pages (#1528). So the spec sets no `source`, and the backtest has no split after a source.
- `docs/tickers/DGS10.md`, section 4: since 1993, the change in the 10-year yield has a correlation of +0.181 with SPY's return on the same day. So on average, IEF has moved against SPY. The rule asks whether the times when it did not are worse for IEF.
- `../literature/expected-returns-ilmanen.md` treats the term premium as time-varying, and warns that its predictive correlations are in sample.

## What the dependency graph says

The draw's suggested edges, from the build as of 2020-01-01, are on VWEHX and HYG, not on IEF. None of them is about the correlation of two series. This thesis uses none of them. `docs/tickers/DGS10.md`, section 6, says that rules that gate Treasuries on the yield's level (`treasury-curve-carry`, `ief-real-yield-cpi`) were rejected. This rule gates on a different measure: a joint movement, not a level.

## The exact rule

- Tickers: IEF, with SPY listed only so that the rule can read its price. Benchmark: IEF bought and held.
- Rebalance: quarterly.
- The grammar has no correlation operator. But the one-bar change of SPY ÷ IEF has a spread of about √(σ²ₛ + σ²ᵢ − 2·cov), and the one-bar change of SPY × IEF has a spread of about √(σ²ₛ + σ²ᵢ + 2·cov). So the correlation is below zero when the first is larger. SPY × IEF is written as `ratio(SPY, ratio(1, IEF))`.
- Signal: `volatility(ratio(ticker(SPY), price), window) > volatility(ratio(ticker(SPY), ratio($one, price)), window)`, with `window: 252` daily bars (one year), on IEF's own score.
- A guard, `ratio(price, ticker(IEF))` equal to 1, keeps SPY out of the book, as in `tlt-cross-asset-momentum`.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- The one-year window is the usual one for an estimated correlation. It was not tuned. This is the first trial of a new family.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above IEF's own from 2003 to 2026, and a smaller largest fall. The rule should be in IEF for most of 2003–2020, when the correlation was mostly negative, and out for much of 2022, when stocks and bonds fell together.

Refuted: if the net Sharpe ratio is not above that of IEF bought and held, or if the largest fall is not smaller. A `rejected` verdict from the harness also refutes it.
