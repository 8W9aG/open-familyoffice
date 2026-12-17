# Crude futures while US crude stocks are low

## The claim

`CL`, the front-month WTI crude future, earns more in the weeks when US commercial crude stocks are well below their mean for the same week of the last five years than in the other weeks. So a rule that holds `CL` only in those weeks, and bills otherwise, earns more for its risk than `CL` bought and held.

## The mechanism

The theory of storage says that a low inventory leaves little to absorb a supply shock. Then the spot price can jump, and holders of the physical good pay a convenience yield to keep it. The futures curve goes into backwardation, so a long holder of the front contract earns a positive roll. Gorton, Hayashi and Rouwenhorst link low inventories to a higher risk premium in commodity futures. The holder of the future earns that premium from hedgers who sell forward to lock in a price. The comparison with the same week of the five years before takes out the seasonal builds in spring and draws in summer, which the market expects and which carry no news.

Who loses: producers and other short hedgers who pay a premium for insurance when stocks are thin.

## The sources

- **Main source:** the first idea in `docs/tickers/CL.md`, the research report on `CL`, with `data_through: 2026-12-15`. The report read the full history up to that day, so the idea carries hindsight, and the backtest splits at that date (`source.sample_end`).
- **The theory:** Gorton, Hayashi and Rouwenhorst (2013), "The fundamentals of commodity futures returns". Its review is still open (#1486), and this unattended run read no outside page, so this thesis gives no sample end or publication date for it. `docs/literature/commodity-futures-facts.md` reviews the earlier paper by Gorton and Rouwenhorst (2006), on the premium of a commodity index.
- **The same idea on other units:** `crude-stocks-yoy-uso-weekly` held `USO` while crude stocks were below their level 52 reports before, and was rejected (Sharpe −0.31 against `USO`'s +0.02). `distillate-stocks-low-ho-cl-weekly` used the same five-year same-week mean for distillate stocks, on `HO` against `CL`, and was rejected. This unit differs from both: it holds the back-adjusted `CL` series, not `USO`, and it compares with five years of the same week, not one.

## What the dependency graph says

Section 4 of `docs/tickers/CL.md` says the latest build has no usable edge into `CL`. The draw's suggested edges (into `6E`, `MGC` and `HE`) do not touch crude. So the thesis uses no edge, and neither agrees nor disagrees with the graph.

## The exact rule

- Each week, read the `stocks` field of `macro-calendar`'s `wpsr.crude`, the last EIA Weekly Petroleum Status Report visible when the rule acts.
- Compute the mean of the stocks 52, 104, 156, 208 and 260 reports back.
- Hold `CL` long while 5 × (stocks − that mean) / stocks is below −0.25, that is, while stocks are more than 5% below the mean, measured against the stocks. Hold three-month bills otherwise.
- Parameters: the lags of 52 to 260 reports and the limit of 5%, both taken from `distillate-stocks-low-ho-cl-weekly` without a search.
- The report's archive starts on 3 August 2011, so the gate has a value only from about August 2016. The rule holds bills before then.
- Benchmark: `CL` bought and held.

## The result expected, and what refutes it

Expected: a small gain at most. The yearly comparison on `USO` failed, and much of the storage premium should show in the curve's roll, which the back-adjusted series keeps but `USO` paid away. If the theory holds, the held weeks' mean return beats the other weeks' and the rule's Sharpe ratio beats `CL`'s.

Refuted if `CL`'s mean weekly return in the low-stock weeks is not above its mean in the other weeks after costs, or if the rule fails the deflated Sharpe ratio, or if the edge does not hold after `data_through`.
