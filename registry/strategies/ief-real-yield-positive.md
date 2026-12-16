# IEF when the 10-year yield is above inflation

Draw `draw-1216032433`: a revise draw for a quarterly strategy in the bonds market, on `ief-real-yield-cpi`. This unit is the third trial of the `ief-real-yield-value` family. This thesis was written before any test.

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
