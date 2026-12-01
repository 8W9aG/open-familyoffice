# Gold's real price against its own trailing mean

Draw `draw-1201222437`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## The claim

Gold's price in real terms reverts to its mean. So hold GLD at the start of each quarter when its price deflated by US CPI is below its trailing 5-year mean, and hold bills otherwise. This rule earns more per unit of risk than holding GLD, because it is out of gold when gold is dear.

## The mechanism

Over long periods an ounce of gold buys a roughly constant basket of goods, Erb and Harvey's "golden constant". When the real price is far above that level, as after a run of fear or of central-bank buying, the later real return tends to be low. The ones who lose to the rule are buyers who pay a high real price for gold as a hedge against inflation, a hedge that held only over very long horizons.

## The sources

- Erb, C. B. and Harvey, C. R. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42. NBER working paper w18706 (January 2013): <https://www.nber.org/papers/w18706>. Only its abstract and indexed summaries were read for this thesis. They say that a real gold price above its historical average suggests below-average real returns over the next 10 years, and that the average is no floor.
- Erb, C. B., Harvey, C. R. and Viskanta, T. (2020). Gold, the golden constant, and déjà vu. *Financial Analysts Journal* 76(4). It returns to the same thesis. It was not read.
- `gold-real-yield` (#1065) tested a different gold signal, the change in the 10-year real yield. This rule doesn't use real yields.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance. Deflator: FRED's `CPIAUCSL`, the CPI for all urban consumers, read as of each date from its vintages.
- Horizon: quarterly. The rule acts at the start of each quarter.
- Signal: `zscore(ratio(price, series(fred.CPIAUCSL)), window)` below `$zero`, with `window: 1260` daily bars (about 5 years) and `zero: 0`.
- Sizing: GLD's whole book when the signal holds, bills otherwise.
- Benchmark: the default, GLD bought and held.

The paper's horizon is 10 years, against an average over a far longer history. GLD's prices start in November 2004, so a 10-year window would leave about 12 years to test. The 5-year window is a compromise chosen before the test, not tuned. It makes the signal closer to a reversal over 5 years than to the golden constant itself.

## The result expected, and what refutes it

Expected: a lower return than GLD, but with a similar or higher Sharpe ratio, and a smaller drawdown, from being out of gold after its runs in 2011 and 2024–2026.

Refuted if its Sharpe ratio is below GLD's, or its mean excess over GLD after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. Gold trended up through most of the sample, so a mean-reversion rule may well lag. That would count against it.
