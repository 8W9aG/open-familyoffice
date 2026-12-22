# Commodity ETFs while US M2 money growth runs above its five-year trend

## Thesis

### Claim

Broad commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, and `SLV`) earn a higher net Sharpe ratio and smaller drawdown when gated by US M2 money growth.
The strategy holds the five ETFs only in quarters where trailing 12-month M2 growth sits above its five-year average.
Otherwise it holds three-month Treasury bills.

### Mechanism

Belke, Bordon, and Hendricks (2014) model how broad monetary liquidity transmits into global commodity prices.
In their framework, manufactured goods prices adjust slowly while storable commodity prices adjust quickly.
When broad money expands faster than its recent trend, excess liquidity lowers the real cost of carrying physical inventories.
It also raises nominal demand.
Because goods prices are sticky in the short run, the monetary shock overshoots into flexible commodity prices first, as Frankel (2006, 2008) describes.
When broad money growth slows below its five-year trend, real financing costs tighten and nominal demand cools.
Holding Treasury bills during below-trend money growth avoids prolonged commodity drawdowns without shorting commodities against inflation spikes.

Buy-and-hold commodity investors and passive index funds stay fully invested through monetary contractions and bear the drawdowns.
Producers who hedge future output in futures markets continue to sell forward during tightening cycles, which presses down commodity returns while liquidity slows.

### Sources

- **Belke, Bordon, and Hendricks (2014),** "Monetary policy, global liquidity and commodity price dynamics", *The North American Journal of Economics and Finance*, Vol. 28, pp. 1–16 (DOI: `10.1016/j.najef.2013.12.003`).
  The paper uses quarterly OECD data from `1970 Q1` to `2008 Q2` (`sample_end: 2008-06-30`, `published: 2014`).
  It finds that global liquidity expansions predict sustained rises in aggregate commodity prices over subsequent quarters.
- **Frankel (2006, 2008),** "The Effect of Monetary Policy on Real Commodity Prices".
  This work appeared as NBER Working Paper 12713 (December 2006) and in *Asset Prices and Monetary Policy* (University of Chicago Press, 2008, pp. 291–333).
  This work supplies the sticky-goods overshooting mechanism linking loose monetary conditions to real commodity prices.
- **Gargano and Timmermann (2014),** "Forecasting commodity price indexes using macroeconomic and financial predictors", *International Journal of Forecasting*, Vol. 30, Issue 3, pp. 825–843 (literature issue `#3802`).
  Their sample runs from `1947` to `2010` and includes money supply growth among quarterly commodity predictors.

Using US `M2SL` as a proxy for global liquidity is this test's choice, not the papers'.
The 60-month baseline mean, the quarterly ETF rebalance, and the five-ETF basket are also this test's choices.

### Dependency graph

None of the five tickers (`DBA`, `DBB`, `DBE`, `USO`, `SLV`) have a ticker research report in `docs/tickers/` yet.
In `registry/graphs/suggested-edges.json` (`all-2020-01-01` build), `DBA` has no suggested edges.
`DBE` and `USO` each have one monthly negative Granger edge from euro-area HICP (`fred/CP0000EZ19M086NEST`, lag 5).
`DBB` has a monthly negative Granger edge from Denmark's three-month interbank rate (`fred/IR3TIB01DKM156N`, lag 3) and a daily positive Granger edge from South African equities (`yahoo-finance/EZA`, lag 1).
`SLV` has three daily positive Granger edges from `NQ=F`, `EEM`, and `QQQ` (all lag 1).
None of these edges involve `fred/M2SL`, and this thesis uses none of them.

### Exact rule and parameters

- **Universe:** Five registered commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, `SLV`), all from `yahoo-finance`.
- **Signal series:** US M2 money stock (`fred.M2SL`, monthly, seasonally adjusted), read strictly from point-in-time ALFRED vintages as known on each rebalance date.
- **Parameters:** `year = 12` (12 monthly observations for trailing one-year M2 growth), `history = 60` (60 monthly observations for the trailing five-year mean of one-year M2 growth), and `zero = 0`.
- **Rebalance:** Start of each calendar quarter (`horizon: quarterly`).
- **Position rule:** Compute trailing 12-month `M2SL` percentage growth and subtract its trailing 60-month mean.
  If the difference is strictly above `0`, hold `DBA`, `DBB`, `DBE`, `USO`, and `SLV` in equal shares (20% each) for the quarter.
  Otherwise hold three-month US Treasury bills (`DTB3`) for the quarter.
- **Benchmark:** Equal-weighted (`1/N`) buy-and-hold of the five commodity ETFs.

### Expected result and refutation

- **Expected:** Net Sharpe ratio above the `1/N` five-ETF benchmark over the full sample and after `2014`.
  It should also show a smaller maximum drawdown and a positive monthly Sharpe gap against the benchmark.
- **Refuted:** The strategy fails to beat the `1/N` benchmark's net Sharpe ratio over the full sample or after `2014`.
  It is also refuted if its Deflated Sharpe Ratio and StepM test fail to separate its alpha from zero after costs.
