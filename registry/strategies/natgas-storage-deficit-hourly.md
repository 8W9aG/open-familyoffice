# Hold natural gas futures by their storage deficit, from each weekly report

Draw `draw-1211053440`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## The claim

When US working gas in storage is below its mean for the same week of the five years before, Henry Hub natural gas futures (NG) earn more than when storage is above it. A rule that holds NG long while storage is in deficit and short while it is in surplus, and changes side in the hour after each weekly report, beats bills after costs.

## The mechanism

The theory of storage says that a long futures position earns a larger premium when inventories are low. A low stock leaves less buffer against a shock to demand or supply, such as a cold week. So holders of the physical good value it more, and hedgers pay more to move price risk to speculators. When stocks are high, the buffer is large and the premium is small or negative.

Natural gas suits the test. Its stocks follow a strong season: they are injected from April to October and withdrawn in winter. So the level alone says little, and the deficit against the same week of past years is the usual measure. The EIA prints that comparison in each weekly report.

Who loses: hedgers who pay a premium to sell forward when stocks are low, and longs, such as index funds, that hold through a surplus.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2012). *The Fundamentals of Commodity Futures Returns.* Hitotsubashi ICS-FS Working Paper FS-2012-E-002, version of January 2012. The repo already reads it in `crude-stocks-momentum-uso-weekly`, which gives its sample as 31 commodity futures from January 1971 to December 2010, with the last excess return to the end of January 2011. So the spec gives the sample end as 2011-01-31 and the publication as 2012. Issue #1486 asks for its review. This run is unattended, so I didn't read the paper again (#1528). I don't claim that its result holds for natural gas in particular.
- The data: the EIA's Weekly Natural Gas Storage Report, registered as `macro-calendar` `ngs.storage` (#1397).

The whole sample of this test, from about December 2024, is after the source's sample end. So all of it is out of sample.

## What the dependency graph says

NG has no research report in `docs/tickers/`. `registry/graphs/all.json` lists `yahoo-finance/NG=F` as a member but commits no edges, and the storage series isn't a member. The rule rests on the theory of storage, not on a graph edge, so the spec has no `edges`.

## The exact rule

- Ticker: NG, NYMEX Henry Hub natural gas futures, Yahoo's continuous front month (`NG=F`) with unadjusted rolls (#464).
- Horizon: hourly. The hourly bars come from Yahoo, which keeps about 730 days of them.
- Signal: S is Lower 48 working gas in storage (`ngs.storage`, field `stocks`, in Bcf) in the last report visible at the bar. M is the mean of S at 52, 104, 156, 208 and 260 reports before (`lag` on the series counts its own weekly values). The score is M − S, the storage deficit.
- Position: long NG while the score is above 0, short while it is below 0 (`side: sign`). So the side can change only at a report, usually Thursday 10:30 ET. The first hourly bar that can see a report acts on it.
- Benchmark: cash (three-month bills, DTB3). Out of the position, the capital earns bills.
- Parameters: `year1` to `year5` = 52, 104, 156, 208, 260 reports; `years` = 5. They are the EIA's own five-year comparison, not fitted.

## The result expected, and what refutes it

I expect a small positive edge with no power to prove it. Two years of hourly bars hold about 100 reports, and the side may change only a few times. So the test is close to one or two long or short holds of NG, a very volatile market. The unadjusted rolls also add a false return at each monthly roll, against a short in contango.

The thesis is refuted if the rule's Sharpe ratio is not above 0 after costs, or if it doesn't beat bills. A positive result that fails the deflated Sharpe ratio doesn't support it.
