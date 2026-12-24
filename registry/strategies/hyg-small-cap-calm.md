# High-yield bonds while small-company shares are calm

Draw `draw-1210083444`: an explore draw for a weekly strategy in the bonds market. It tests the second idea in the research report on `BAMLH0A0HYM2` (`docs/tickers/BAMLH0A0HYM2.md`, `data_through: 2026-12-07`). This thesis was written before any test.

## In brief

- **Claim:** HYG earns more for its risk in the weeks when IWM's volatility is below its usual level.
- **Rule:** Each week, hold HYG while IWM's 21-day volatility is at or below its 252-day mean, else bills.
- **Result:** Sharpe +0.07 against HYG's +0.25 from 2007 to 2026, with a drawdown of 20% against 35%; rejected.

## The claim

HYG (the iShares high-yield corporate bond ETF) earns more for its risk in the weeks when the Russell 2000 (`IWM`) is calmer than usual. A rule that holds HYG only in those weeks, and bills in the other weeks, has a higher Sharpe ratio than HYG bought and held, after costs.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). The put is worth more when the volatility of the assets is higher. Small companies are close to the issuers of high-yield bonds, so the volatility of their shares is a market reading of that asset volatility. Huang and Kong (2003) find that the Russell 2000's volatility explains much of the monthly change in high-yield spreads. When small-company shares become volatile, spreads widen and HYG loses. When they are calm, HYG earns its carry with few losses.

The rule needs more than that same-month link: it needs the volatility to lead HYG's returns. Two things can make it lead. First, volatility persists, so a volatile month tends to be followed by a volatile month. Second, the bonds that HYG holds trade over the counter and their prices adjust slowly to the equity market (Kwan 1996). The side that loses is a holder of high-yield credit that sells late, after the spread has widened.

## The sources

- **The research report on `BAMLH0A0HYM2`** (`docs/tickers/BAMLH0A0HYM2.md`, section 8, the second idea), which read the whole history up to `data_through: 2026-12-07`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-07`. No span after the source exists yet, so the after-the-source check can't judge it.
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

## The test

`uv run python scripts/backtest.py hyg-small-cap-calm`, from 17 April 2007 to 9 December 2026 (4,945 daily periods), with the harness's costs, before UK tax.

## The result

**Rejected.** The rule returned +1.8% a year with a Sharpe ratio of +0.07, against +3.7% a year and +0.25 for HYG bought and held. Its largest loss was 20.2%, against HYG's 35.2%. It held HYG 59% of the time. Its deflated Sharpe ratio was 0.618 against the level of 0.95, StepM did not reject a zero alpha, and its mean excess over HYG after costs and tax was below 0. In the weeks that it held HYG, its return was not above HYG's: the exposure-matched null put it at the 13th percentile (p = 0.87).

**The thesis did not hold.** The gate cut the largest loss, as expected, but the Sharpe ratio fell, which refutes the thesis. Three things went against it:

- **It left late in 2008.** The gate opens only after 252 bars, so the rule held bills until May 2008. It then held HYG from 13 May to 16 July and from 12 August to 24 September 2008, the first weeks after Lehman Brothers failed. Its largest loss ran from 19 May 2008 to 9 March 2009, and it lost 7.8% in 2008, against HYG's 18.7%.
- **It chose the wrong half of the calm years.** It held HYG about half the time in 2014 and 2015, and lost 5.8% and 9.8%, against HYG's +1.1% and -5.8% held all year. In those years high-yield spreads widened while IWM's volatility stayed near its mean, so the gate gave no sign of the credit stress, and its switches in and out paid costs.
- **It did what was expected in 2020 and 2022.** It left HYG on 12 February 2020, before the crash, and came back on 21 July. In 2022 it held HYG 24% of the time and lost 5.7%, against HYG's 11.7%. These gains were too small to make up for the years above.

The after-the-source check can't judge the rule: the source's `sample_end` is 7 December 2026, so only 2 periods come after it.

## What the unit had to do without

- **The bond market's own volatility.** IWM is a proxy for the volatility of high-yield issuers' assets. An index of high-yield option-adjusted spreads, or the volatility of HYG itself, would measure credit stress directly. `BAMLH0A0HYM2` is registered, and `hyg-credit-spread-value` already tests a spread level.
- **A pre-2007 sample.** HYG starts in April 2007, and the one-year warm-up leaves the gate closed until May 2008, so the test sees few credit stresses. The spec's `wanted` names the index's total return from FRED, which starts in 1986. HYG's history does not overlap Huang and Kong's sample (1997 to 2002).

## Literature

Huang and Kong (2003) already has a literature issue, #2298, and Kwan (1996) is cited by `hyg-equity-lead`. No new issue was opened.
