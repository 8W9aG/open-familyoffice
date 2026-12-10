# High-yield bonds while small-company shares are calm

Draw `draw-1210083444`: an explore draw for a weekly strategy in the bonds market. It tests the second idea in the research report on `BAMLH0A0HYM2` (`docs/tickers/BAMLH0A0HYM2.md`, `data_through: 2026-12-07`). This thesis was written before any test.

## The claim

HYG (the iShares high-yield corporate bond ETF) earns more for its risk in the weeks when the Russell 2000 (`IWM`) is calmer than usual. A rule that holds HYG only in those weeks, and bills in the other weeks, has a higher Sharpe ratio than HYG bought and held, after costs.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). The put is worth more when the volatility of the assets is higher. Small companies are close to the issuers of high-yield bonds, so the volatility of their shares is a market reading of that asset volatility. Huang and Kong (2003) find that the Russell 2000's volatility explains much of the monthly change in high-yield spreads. When small-company shares become volatile, spreads widen and HYG loses. When they are calm, HYG earns its carry with few losses.

The rule needs more than that same-month link: it needs the volatility to lead HYG's returns. Two things can make it lead. First, volatility persists, so a volatile month tends to be followed by a volatile month. Second, the bonds that HYG holds trade over the counter and their prices adjust slowly to the equity market (Kwan 1996). The side that loses is a holder of high-yield credit that sells late, after the spread has widened.

## The sources

- **The research report on `BAMLH0A0HYM2`** (`docs/tickers/BAMLH0A0HYM2.md`, section 7, the second idea), which read the whole history up to `data_through: 2026-12-07`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-07`. No span after the source exists yet, so the after-the-source check can't judge it.
- **Huang and Kong (2003)**, issue #2298, not reviewed yet. Its sample is January 1997 to July 2002, and it is a 2003 NYU Stern working paper. Its regressions are of the same month, so none of it is a forecast. A lead is a further claim of this thesis.
- **Kwan (1996)**, which `hyg-equity-lead` already cites, for the slow adjustment of bond prices to stock prices.

## What the dependency graph says

No ticker report exists for HYG or IWM in `docs/tickers/`. The report on `BAMLH0A0HYM2` says that the graph's link from that spread to IWM the next day was an artefact of the dates, and that it vanished when each value was placed on the day it describes. The rule reads IWM's own prices, not the spread, and it uses no edge of the graph (build of 2026-12-08). The spec names none.

## The exact rule

- **Universe:** HYG only. IWM is listed as a ticker only so that the rule can read it. A when-clause that is true only on HYG (its price over HYG's price is exactly 1) keeps IWM out of the book, as in `hyg-equity-crash-exit` (#1411).
- **Signal:** IWM's volatility over the last 21 daily bars (about one month, the period of Huang and Kong's regressions): the standard deviation of its one-bar returns.
- **Gate:** hold HYG while that volatility is at or below its own mean over the last 252 daily bars (about one year). Else hold three-month Treasury bills. The 21 and the 252 are fixed before the test and are not searched.
- **Rebalance:** weekly, at the harness's weekly bar.
- **Benchmark:** HYG bought and held.

## The result expected, and what refutes it

Expected: the rule is out of HYG in 2008, in March 2020 and in 2022, and so has a much smaller largest loss than HYG, and a higher Sharpe ratio. It gives up some carry in the calm weeks after each crisis, while the one-year mean is still high.

Refuted if the net Sharpe ratio is not above HYG's, or if it fails the deflated Sharpe ratio. `hyg-equity-lead` failed with a daily signal from equity returns because its switches cost more than they earned. A volatility gate switches less often, but costs can still refute it.
