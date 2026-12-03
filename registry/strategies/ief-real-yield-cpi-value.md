# IEF when the CPI real yield is high

Draw `draw-1203221154`: a revise draw for a quarterly strategy in the bonds market, on `ief-real-yield-value`. This is trial 2 of the family `ief-real-yield-value`. This thesis was written before any test.

## In brief

- **Claim:** A real yield, the 10-year yield less the 12-month CPI change, that is high against its past marks a cheap bond.
- **Rule:** Each quarter, hold IEF if that real yield is above its five-year mean, else bills.
- **Result:** Sharpe +0.14 against IEF's +0.17 from 2002 to 2026, with a drawdown of 10% against 25%; rejected.

## The claim

At the start of each quarter, hold IEF (the 7–10 year Treasury fund) when the 10-year real yield is high against its own last five years, and bills otherwise. The real yield here is the paper's form: the nominal 10-year Treasury yield (FRED's `DGS10`) less an inflation forecast. The forecast is US CPI's change over its last 12 monthly values (`CPIAUCSL`, as known then). A real yield that is high against its past marks a cheap bond, so the rule earns more per unit of risk than IEF bought and held.

## What failed in the first trial, and what this trial changes

The first trial, `ief-real-yield-value`, used the 10-year TIPS yield (`DFII10`) as the real yield. It earned the same Sharpe ratio as IEF (+0.12 each, 2008 to 2026) with half of IEF's exposure, and no excess over IEF after costs. Its verdict is `rejected`. Its write-up gives three reasons that it could not test the paper's claim well:

1. **The measure.** The TIPS yield holds an inflation risk premium and a liquidity premium, and the paper's real yield holds neither. TIPS were illiquid in late 2008, and their yield jumped then for that reason, not because nominal bonds were cheap.
2. **A short sample.** `DFII10` starts in 2003, so its five-year mean starts in 2008. That gave 75 quarterly decisions in few long spells.
3. **The cross-section,** which this trial can't change: the registry still has one US bond fund to time, not ten countries' bonds.

This trial changes only the measure. It reads the real yield as the paper builds it, a nominal yield less an inflation forecast. The 12-month CPI change stands in for the paper's survey forecast, which is paid. `DGS10` and `CPIAUCSL` both start decades before IEF, so the signal has a value from IEF's first bar in 2002. That adds about six years and the 2008 crisis to the test. The five-year window and the rule's form stay as they were, so that the change of measure is the only change.

## The mechanism

A bond's real yield is what its holder earns over inflation. When it is high against its past, the term premium is probably also high, and a high term premium forecasts higher bond returns over the next quarters. Asness, Moskowitz and Pedersen (2013) find this across ten countries' government bonds: the bonds with the highest real yield (the 10-year yield less a 5-year inflation forecast) beat those with the lowest by 2.0% a year, with a Sharpe ratio of 0.73.

A nominal yield less recent inflation is high in two cases. Either the yield is high, or inflation has fallen and the yield has not yet followed. In both, a bond holder is paid well over the inflation of the time. The traders who lose to the rule are the buyers who hold duration when the real yield is low, such as investors who must match liabilities whatever the price, and who then take the losses when the real yield goes back up.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *The Journal of Finance* 68(3), 929–985, June 2013. Read for the first trial in the authors' copy, <https://pages.stern.nyu.edu/~lpederse/papers/ValMomEverywhere.pdf>. The paper says: "All series are monthly and end in July 2011." Sample end: 2011-07-31 (the paper gives only the month). Published: the June 2013 issue, so the `source` field gives the year, 2013.

The paper's inflation forecast is from Consensus Economics. The 12-month CPI change in its place is this trial's choice, not the paper's.

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: quarterly.
- The signal is the real yield's distance from its five-year mean, in two parts that each count their own series' values:
  - The yield's part: `DGS10` less its mean over its last 1,260 daily values, divided by 100 to make it a fraction.
  - The inflation part: the 12-month CPI change less its mean over its last 60 monthly values.
- Hold IEF with the whole book when the yield's part is above the inflation part, that is, when the real yield is above its five-year mean. Else hold bills.
- The mean of a difference is the difference of the means, so this is the real yield against its own mean. The rule splits it in two because a node that reads a daily and a monthly series counts each series' own values (#1074), so the two must each have a window in their own units.
- The window of five years follows the paper's 5-year look-back for value and the first trial. It was not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's own, with a smaller drawdown, from 2002 to now. The rule should be in IEF in 2008–2009, when inflation fell faster than the yield, and out in 2021–2022, when CPI inflation rose to 9% and the real yield was far below its mean.

Refuted: if the Sharpe ratio is not above IEF bought and held, or if the excess over IEF after the paper's sample end is not above 0. A `rejected` verdict from the harness also refutes it.

## The test

`uv run python scripts/backtest.py ief-real-yield-cpi-value`, on 2026-12-03. It ran on daily bars from 2002-10-02 to 2026-12-01 (6,080 bars), as trial 2 of the family `ief-real-yield-value`. The rule acts once a quarter. `--family` reran the first trial for the new count of trials. Its verdict stays `rejected`.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.643 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha. The mean excess over IEF after costs and tax is −0.0013% a bar. So the three gating checks failed.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +2.3% | +2.7% |
| Volatility | 4.1% | 6.8% |
| Sharpe ratio | +0.144 | +0.170 |
| Max drawdown | −9.9% | −24.5% |

The rule was in IEF for 38% of the time, with a beta of 0.37 to IEF. Its costs were 1.9% in total over 24 years. It was out from 2002 to 2006, when inflation was high against its past and IEF rose. It was out for all of 2008, so it missed the rally of late 2008. It was in for most of 2009 to mid-2010 and 2013Q3 to mid-2016. It was out from late 2016 to mid-2023, but for 2019Q2, so it missed the whole fall of 2022. It was in from 2023Q3 to now.

**After the source.** The split is at the paper's sample end, 2011-07-31. Before it (2,223 bars) the rule's Sharpe ratio was 0.66 and IEF's 0.73, with a mean excess of −0.010% a bar. After it (3,857 bars) the rule's Sharpe ratio was 0.52 and IEF's 0.24, with a mean excess over IEF of +0.002% a bar, above 0. These are the harness's split Sharpe ratios, so they aren't on the scale of the full-period ones above.

**Did the thesis hold?** No. Its first test of refutation fails: the Sharpe ratio is below IEF's over the whole sample. The excess after the paper's sample end is above 0, but nearly all of it is the year 2022, when CPI inflation of 9% kept the rule out. Before the paper's sample end, the CPI measure kept the rule out of IEF from 2002 to 2006 and in 2008, while bonds rose. As in the first trial, a high real yield marked a lower-risk time to hold IEF, with less than half the drawdown, but not a time of higher return.

The change of measure did not fix what failed. The 12-month CPI change looks back, and the paper's survey forecast looks forward. In 2005–2006 and in mid-2008, energy prices lifted the 12-month CPI change for a time, so the real yield looked low when the survey's would not have. So the 2008 problem of the first trial, a measure that moved for a reason other than value, came back in another form.

## What it had to do without

- **A forecast of inflation.** The paper subtracts a 5-year forecast from Consensus Economics, which is paid. The 12-month CPI change in its place moves with energy prices, which a forecast mostly sees through.
- **The cross-section.** As for the first trial, the registry has no tradable bond fund for each of the paper's ten countries, so this rule times one US bond against its own past.
- **Few decisions.** 97 quarterly decisions in long spells, with 13 switches.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- The Philadelphia Fed's Survey of Professional Forecasters' 10-year CPI forecast, which is free and starts in 1991. It is a forecast, as the paper's is, so it would not move with the energy prices that misled this trial.
- The OECD's long-term government bond yields and CPI for the paper's ten countries, on FRED (`IRLTLT01..M156N`), with bond returns for each country, so that a later trial ranks countries as the paper does.

## Literature

The paper is reviewed already in `docs/literature/value-momentum-everywhere.md` (#397). This trial cites no other source, so no new literature issue was opened.
