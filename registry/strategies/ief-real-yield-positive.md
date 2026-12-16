# IEF when the 10-year yield is above inflation

Draw `draw-1216032433`: a revise draw for a quarterly strategy in the bonds market, on `ief-real-yield-cpi`. This unit is the third trial of the `ief-real-yield-value` family. This thesis was written before any test.

## In brief

- **Claim:** A bond whose 10-year yield is above trailing inflation is not dear, and pays more per unit of risk than one held always.
- **Rule:** Each quarter, hold IEF if the 10-year yield is above 12-month CPI inflation, else bills.
- **Result:** Sharpe +0.24 against IEF's +0.18 from 2002 to 2026, with a drawdown of 10% against 25%; rejected.

## The claim

At the start of each quarter, hold IEF if the US real yield is above zero, and hold bills otherwise. The real yield is the same as in `ief-real-yield-cpi`: the 10-year Treasury yield (FRED's `DGS10`) less the CPI inflation of the last 12 months (`CPIAUCSL`). A bond that pays less than inflation is dear, and a bond that pays more than inflation is not. So the rule earns more per unit of risk than IEF bought and held.

## What failed in the unit it revises

`ief-real-yield-cpi` held IEF when the real yield was above its own five-year mean. Its verdict is `rejected`: a Sharpe ratio of +0.14 against IEF's +0.17 from 2002 to 2026. Its write-up names the cause. From 1981 to 2020 the 10-year yield fell. In a long trend the real yield stays below its trailing five-year mean, so the rule stayed out of bonds while they gained, in 2002–2006 and 2016–2020. The comparison with the trailing mean made the signal follow the trend in yields, not the value of the bond.

This revision changes the anchor, and nothing else. It compares the real yield with zero, not with its own past. Zero is a fixed level that the data did not choose. It does not move with a trend in yields. Asness, Moskowitz and Pedersen (2013) also use the level of the real yield, not its change against its own past: they rank countries by it.

## The mechanism

A real yield above zero pays the holder for inflation and for the term risk. A real yield below zero pays the holder less than inflation. That happens when inflation surprises up and the yield has not yet caught up, as in 2021–2022 and 2011. In those times the yield is likely to rise to catch inflation, and the bond falls. So a negative real yield marks a bond that is dear, and the rule holds bills. The traders who lose to the rule are the holders who must keep duration at any price, such as index funds and liability-matched buyers. They take the losses when yields rise to catch inflation.

Trailing inflation stands in for the paper's survey forecast, as in the unit it revises. It moves after the event. When CPI falls fast, as in 2009, the real yield looks high, and the rule holds IEF.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *The Journal of Finance* 68(3), 929–985, June 2013. Reviewed in `docs/literature/value-momentum-everywhere.md`. The paper says: "All series are monthly and end in July 2011." Sample end: 2011-07-31 (the paper gives only the month). Published: 2013 (the June 2013 issue, with no day).

## What the dependency graph says

IEF has no ticker report in `docs/tickers/`. The committed graph files (`registry/graphs/all.json` and `registry/graphs/suggested-edges.json`) name no edge into IEF. This thesis uses no edge from the graph.

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: quarterly.
- Signal: `DGS10 > 100 × π`, where π is `return(CPIAUCSL, 12)`, the CPI inflation of the last 12 monthly values. Each series is read as known at each bar from FRED's vintages.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- No parameter is tuned. Zero is the threshold that the claim gives. The 12-month inflation is the usual one-year inflation rate, as in the unit it revises.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's own, with a smaller drawdown, from 2002 to now. The rule should be in IEF for most of 2002–2020, and out of IEF from 2021 to mid-2023, when inflation was above the 10-year yield.

Refuted: if the Sharpe ratio is not above IEF bought and held, or if the excess over IEF after the paper's sample end is not above 0. A `rejected` verdict from the harness also refutes it.

## The test

`uv run python scripts/backtest.py ief-real-yield-positive`, on 2026-12-16, then `--family` to rerun the family. It ran on daily bars from 2002-10-02 to 2026-12-15 (6,090 bars), as the third trial of the `ief-real-yield-value` family. The rule acts once a quarter. The family rerun put 3 trials in each member's record. The verdicts of `ief-real-yield-value` and `ief-real-yield-cpi` stay `rejected`.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.834 over 3 trials, below the level of 0.95. StepM does not reject a zero alpha. These are the two failed gating checks. The excess over IEF after costs and tax passes.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +2.9% | +2.8% |
| Volatility | 5.2% | 6.8% |
| Sharpe ratio | +0.24 | +0.18 |
| Max drawdown | −9.9% | −24.5% |

The rule was in IEF for 72% of the time, with a beta of 0.60 to IEF. Its costs were 1.5% in total over 24 years. It was in IEF from 2002 to 2007, in 2009 to mid-2011, mid-2013 to 2019 (apart from one quarter in 2017), two single quarters in 2020 and 2021, and from 2023Q4 to now. It was out in 2008, from 2011Q3 to 2013Q2, from 2019Q4 to 2020Q2, and from 2021Q3 to 2023Q3. So it missed the falls of 2021–2022 and the 2013 taper, but it also missed the gains of 2008, 2011 and early 2020. In-market, its return was the same as IEF's (an excess of −0.000001 a bar), and the exposure null puts it at the 65th percentile (p = 0.35). So the timing added little beyond holding IEF for 72% of the time.

**After the source.** The split is at the paper's sample end, 2011-07-31. Before it (2,223 bars), the rule's Sharpe ratio was 0.56 and IEF's 0.76, with a mean excess over IEF of −0.000075 a bar. After it (3,867 bars), the rule's was 0.62 and IEF's 0.26, with a mean excess of +0.000041 a bar, above 0. These are the harness's split Sharpe ratios, so they aren't on the scale of the full-period ones above.

**Did the thesis hold?** In part, but not by the harness's test. Both tests of refutation pass: the Sharpe ratio is above IEF's (+0.24 against +0.18), and the excess over IEF after the paper's sample end is above 0. The fixed anchor did what the revision set out to do: the rule held bonds through 2002–2007 and 2013–2019, where the five-year mean kept `ief-real-yield-cpi` out. It is the best of the three trials. But the harness rejects it. Over 3 trials, a gain of 0.06 in Sharpe ratio is not distinct from luck, and the gain comes from a few calls: chiefly out of IEF in 2021–2023. Before the paper's sample end the rule lost to IEF, because inflation spikes in 2008 and 2011 took it out of bonds just before they rallied in a flight to safety.

## What it had to do without

- **The paper's inflation forecast.** As in the unit it revises, trailing 12-month CPI inflation stands in for a survey forecast. In 2008 and 2011 an oil-driven spike in CPI made the real yield negative for a time, though the market expected inflation to fall. A survey forecast would likely have kept the rule in IEF then.
- **The cross-section.** The paper ranks ten countries' bonds by real yield. This rule times one US bond against zero.
- **A short count of calls.** The rule switched 12 times in 24 years. A few calls set the result, so the deflated Sharpe ratio cannot tell it from luck.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the Philadelphia Fed's Survey of Professional Forecasters' 10-year CPI forecast, which is free and starts in 1991. It would give the paper's own real yield, and would not swing with an oil-driven spike in CPI.

## Literature

The paper is reviewed already in `docs/literature/value-momentum-everywhere.md` (#397). No new source was cited, so no literature issue was opened.
