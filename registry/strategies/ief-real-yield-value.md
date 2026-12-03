# IEF when the real yield is high

Draw `draw-1203061428`: an explore draw for a quarterly strategy in the bonds market. The draw suggested AGG, HYG, IEF and TLT, with Yahoo Finance prices. This thesis was written before any test.

## In brief

- **Claim:** A real yield that is high against its past marks a cheap bond.
- **Rule:** Each quarter, hold IEF if the 10-year TIPS yield is above its 1,260-day mean, else bills.
- **Result:** Sharpe +0.12 against IEF's +0.12 from 2008 to 2026, with a drawdown of 14% against 25%, under decision rule version 6 (#1562); rejected.

## The claim

At the start of each quarter, hold IEF (the 7–10 year Treasury fund) if the 10-year TIPS yield (FRED's `DFII10`) is above its mean over the last 1,260 daily values, which is about five years. Hold bills otherwise. A real yield that is high against its own recent past marks a cheap bond. So the rule earns more per unit of risk than holding IEF, and it is out of IEF in the years when the real yield is low and bonds are dear.

## The mechanism

A bond's real yield is what its holder earns over inflation. When it is high against its past, the term premium that the holder is paid is probably also high, and a high term premium forecasts higher bond returns over the next quarters. Asness, Moskowitz and Pedersen (2013) find this across ten countries' government bonds: the bonds with the highest real yield (the 10-year yield less a 5-year inflation forecast) beat those with the lowest by 2.0% a year, with a Sharpe ratio of 0.73. That is the most reliable of their bond value measures. Their main measure, the 5-year change in the 10-year yield, gives a Sharpe ratio of only 0.18.

This thesis makes two changes that the paper does not make. The paper ranks countries against each other at each date. This rule compares one country's real yield with its own last five years, so it times one bond in place of ranking several. The paper's real yield uses analysts' inflation forecasts from Consensus Economics. This rule uses the TIPS yield, the real yield that the market prices, which is public each day.

The traders who lose to the rule are the buyers who hold duration when real yields are low, such as investors who must match liabilities whatever the price, and who then take the losses when real yields go back up.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *The Journal of Finance* 68(3), 929–985, June 2013. Read in the authors' copy, <https://pages.stern.nyu.edu/~lpederse/papers/ValMomEverywhere.pdf>, by text extraction. The paper says: "All series are monthly and end in July 2011." Its government bond sample is January 1982 to July 2011, and Table I's fixed income panel is 01/1983 to 07/2011. Sample end: 2011-07-31 (the paper gives only the month). Published: the June 2013 issue. The `source` field gives the year, 2013, because the paper states no day.

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: quarterly.
- Signal: `series(fred.DFII10) > mean(series(fred.DFII10), window)`, with `window: 1260` daily values of the series.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- The window of five years follows the paper's 5-year look-back for value. It was not tuned. This is the family's only trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's own, with a smaller drawdown, from 2008 (the first quarter with five years of `DFII10`) to now. The rule should be out of IEF for much of the low real yields of 2012–2021, and in IEF after real yields rose in 2022–2023.

Refuted: if the Sharpe ratio is not above IEF bought and held, or if the excess over IEF after the paper's sample end is not above 0. A `rejected` verdict from the harness also refutes it.

## The test

`uv run python scripts/backtest.py ief-real-yield-value`, on 2026-12-03. It ran on daily bars from 2008-04-02 to 2026-12-01 (4,697 bars), as one trial of a new family. The rule acts once a quarter.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio is 0.969 over 1 trial, above the level of 0.95. StepM does not reject a zero alpha, and the excess over the benchmark after costs and tax is about 0 (−0.0011% a bar). So those two checks failed.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +1.9% | +2.1% |
| Volatility | 4.7% | 6.9% |
| Sharpe ratio | +0.124 | +0.124 |
| Max drawdown | −13.5% | −24.5% |

The rule was in IEF for 49% of the time, with a beta of 0.47 to IEF. Its costs were 1.2% in total over 18 years. It was in IEF at the end of 2008 and in early 2009, then out from 2009 to 2013. It was mostly in from 2014 to mid-2019, out from late 2019 to mid-2022, and in from 2022Q3 to now. So it missed most of the 2022 fall, but it was in for the fall of late 2022.

**After the source.** The split is at the paper's sample end, 2011-07-31. Before it (840 bars) the rule's Sharpe ratio was 0.70 and IEF's 0.68. After it (3,857 bars) the rule's was 0.37 and IEF's 0.24, with a mean excess over IEF of +0.001% a bar, above 0. These are the harness's split Sharpe ratios, so they aren't on the scale of the full-period ones above.

**Did the thesis hold?** Only narrowly, and not in the way it claimed. Its two tests of refutation pass: the Sharpe ratio is above IEF's (by less than 0.001), and the excess after the paper's sample end is above 0. But the rule did not earn more per unit of risk in any useful amount. It earned the same Sharpe ratio as IEF with about half the exposure, and it cut the worst drawdown by 11 points. A high real yield marked a lower-risk time to hold IEF, not a time of higher return.

## What it had to do without

- **The paper's measure.** The paper's real yield is the 10-year yield less a 5-year inflation forecast from Consensus Economics, which is paid. This rule uses the 10-year TIPS yield, which also holds an inflation risk premium and a liquidity premium. TIPS were illiquid in late 2008, and their yield jumped then for that reason.
- **The cross-section.** The paper ranks ten countries' bonds. The registry has no tradable bond fund for each country, so this rule times one US bond against its own past, which is a different claim.
- **A short sample.** `DFII10` starts in 2003, so the five-year mean starts in 2008. That leaves 75 quarterly decisions, in few long spells, so the result rests on 11 switches.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- The Philadelphia Fed's Survey of Professional Forecasters' 10-year CPI forecast, which is free and starts in 1991. It would give the paper's own real yield, the 10-year yield less a survey forecast. With the Federal Reserve's Gurkaynak-Sack-Wright curve, it would also give a test from the 1990s.
- The OECD's long-term government bond yields and CPI for the paper's ten countries, on FRED (`IRLTLT01..M156N`), with bond returns for each country. That would let a later trial rank countries as the paper does.

## Literature

The paper is reviewed already in `docs/literature/value-momentum-everywhere.md` (#397). No new literature issue was opened.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/ief-real-yield-value.json`) has a DSR of 0.703, against 0.969 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.
