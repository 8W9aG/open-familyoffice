# Hold natural gas futures in the weeks when US gas storage is in deficit

Draw `draw-1225163600`: an explore draw for a weekly strategy in the futures market. It tests the first idea in the research report on `NG` (`docs/tickers/NG.md`, `data_through: 2026-12-22`). This thesis was written before any test.

## The claim

Henry Hub natural gas futures (`NG`) earn more in the weeks when US working gas in storage is below its mean for the same week of the five years before than in the other weeks. A rule that holds `NG` only in the deficit weeks, and bills otherwise, earns more than bills after costs.

## The mechanism

The theory of storage says that a low stock leaves little to absorb a shock, such as a cold spell. Holders of the physical gas then value it more, the futures curve slopes down, and hedgers pay speculators more to carry the price risk. When the stock is high, the curve slopes up, and a holder of the front contract pays to roll it. The report on `NG` shows how large that payment is: the back-adjusted series lost 99.7% from 2000 to 2026, while the raw price fell by 26%. So a rule that stays out while gas is plentiful could avoid the weeks when the roll costs most.

The comparison with the same week of past years takes out the season, which the curve already prices.

Who loses: hedgers who pay for insurance when stocks are thin. In the surplus weeks, the losers are the holders that the rule leaves behind, such as index funds that hold gas at all times.

## The sources

- **Main source:** the first idea in section 8 of `docs/tickers/NG.md`, with `data_through: 2026-12-22`. The report read the whole history up to that day, so the idea carries hindsight. The spec splits the backtest at that date (`source.sample_end`), which leaves almost no span after it.
- **The theory:** Gorton, Hayashi and Rouwenhorst (2013), reviewed in `docs/literature/commodity-futures-fundamentals.md`. They find that low inventories predict higher futures returns across 31 commodities. The review was made from the abstract, and it gives no coefficient for natural gas. `natgas-storage-deficit-hourly` gives the paper's sample end as January 2011. The whole of this test falls after that.
- **The same idea on other units:** `natgas-storage-deficit-hourly` was long in deficit and short in surplus, on about two years of hourly bars, and was rejected with 10 changes of side. `crude-stocks-low-cl-weekly` and `distillate-stocks-low-ho-cl-weekly` used the same mean on oil and were rejected. So the prior is weak.

This unit revises `natgas-storage-deficit-hourly`, so it names it as its `family`. It changes two things that the write-up there gave as faults: the bars are daily and back-adjusted at each roll, and the sample is about 12 years in place of two. It also drops the short side. The largest jumps in `NG` are upward, so a short position carries a risk that the theory doesn't pay for.

## What the dependency graph says

Section 4 of `docs/tickers/NG.md` says that the latest build has no usable edge for `NG`. The storage series isn't a member of the graph. So the thesis uses no edge, and it neither agrees nor disagrees with the graph.

## The exact rule

- **Ticker:** `NG`, Yahoo's continuous front month, back-adjusted by ratio at each roll.
- **Signal:** `stocks` in `macro-calendar`'s `ngs.storage`, Lower 48 working gas in Bcf, from the last weekly report visible when the rule acts. Its mean is that of the stocks 52, 104, 156, 208 and 260 reports before.
- **Position:** each week, hold `NG` long at full weight while the mean less the stocks is above 0. Hold three-month bills otherwise.
- **Parameters:** the five lags, the count of 5 years and the line at 0. All come from `natgas-storage-deficit-hourly`, and none is fitted or searched.
- **Start:** the stored reports start on 7 January 2010, so the mean needs 261 reports, to about January 2015.
- **Benchmark:** cash. `NG` held all the time lost most of its value, so any rule that is often in bills beats it. Bills are the harder and more honest test.

## The result expected, and what refutes it

I expect a small effect at most. The five-year deficit is printed in each EIA report, so the market knows it, and the two tests on oil found nothing. At a volatility of more than 50% a year, compounding alone costs a full position over 10% a year.

The thesis is refuted if any of these holds:

- `NG`'s mean return in the deficit weeks is not above its mean in the surplus weeks.
- The rule's net Sharpe ratio over bills is not above 0.
- The rule fails the deflated Sharpe ratio, counted over its family.
