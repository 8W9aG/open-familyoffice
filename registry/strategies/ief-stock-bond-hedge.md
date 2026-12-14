# IEF while it hedges stocks

Draw `draw-1214091528`: an explore draw for a quarterly strategy in the bonds market. The draw suggested VWEHX, AGG, IEF, HYG and TLT, with Yahoo Finance prices. This thesis was written before any test.

## In brief

- **Claim:** IEF earns more per unit of risk while its returns move against SPY's.
- **Rule:** Each quarter, hold IEF while its one-year daily correlation with SPY is below zero, else bills.
- **Result:** Sharpe +0.22 against IEF's +0.18 from 2002 to 2026, with a drawdown of 22% against 25%; rejected.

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

## The test

`uv run python scripts/backtest.py ief-stock-bond-hedge`, on 2026-12-14. It ran on daily bars from 2002-10-02 to 2026-12-11 (6,088 bars), as the first trial of a new family. The first signal needs 252 bars, so the rule first acts in 2003Q4. It acts once a quarter.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.865 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The excess after costs and tax passed.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +2.9% | +2.8% |
| Volatility | 5.9% | 6.8% |
| Sharpe ratio | +0.22 | +0.18 |
| Max drawdown | −21.7% | −24.5% |

The rule was in IEF for 78% of the time, with a beta of 0.75 to IEF. Its costs were 1.1% in total over 24 years. It held IEF from 2003Q4 to 2005Q1, from 2005Q3 to 2006Q2, and from 2007Q3 to 2022Q3. It was out from 2022Q4 to 2025Q2, and in again from 2025Q3 to 2026Q2.

While the rule was in IEF, its return was the same as IEF's (the in-market excess was −0.00008% a bar). Against random choices of the same share of days in IEF, it was at the 45th percentile (p = 0.55). So the signal did not choose better days than chance. The higher Sharpe ratio and the smaller fall come from fewer days in IEF, not from better days.

**Did the thesis hold?** No. The two tests of refutation in the thesis pass narrowly: the Sharpe ratio is above IEF's, and the largest fall is smaller. But the harness rejected the rule, and that also refutes it. The thesis expected the rule to be out for much of 2022. It was not. A one-year window still read a negative correlation through the first three quarters of 2022, so the rule held IEF through most of that fall. It turned positive only in October 2022, near the low in IEF, and then kept the rule out of the recovery of 2023 to mid-2025. The signal lags the change of regime by about a year, which is the length of its window.

**The competing view.** The result does not favour the view that a positive correlation earns a higher term premium either. The rule's in-market return equals IEF's, so the days when the correlation was positive were not better or worse for IEF in any useful amount. There are only two spells with a positive correlation in 24 years (2005–2007 and 2022–2025), so the test has little power to tell the two views apart.

## What it had to do without

- **A short history.** IEF starts in 2002. The 2002–2021 sample had a negative stock–bond correlation almost all the time, so the rule had few changes of regime to act on. The positive regime of the 1970s to the 1990s is not in the sample.
- **A correlation built from spreads.** The grammar has no correlation operator, so the rule compares the spread of the one-bar changes of SPY ÷ IEF and SPY × IEF. This gives the sign of the correlation, not its size. A rule that needs a threshold other than zero needs a `correlation` operator.
- **No source.** This unattended run did not read external pages. The spec has no `source`, so there is no after-source split. Literature issue #3047 asks for a review of the paper that gives the competing view.

## Literature issues

- #3047: Campbell, Sunderam and Viceira (2017), *Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds*.
