# Gold's real price against its own trailing mean

Draw `draw-1201222437`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Gold's real price reverts to its mean, so gold is a buy when it is cheap in real terms.
- **Rule:** Each quarter, hold GLD when its price deflated by US CPI is below its 5-year mean, else bills.
- **Result:** Sharpe +0.16 against GLD's +0.38 from 2010 to 2026, with a drawdown of 20% against 46%; rejected.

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

## Amendment after a run that held nothing

The first run of the rule above held GLD 0% of the time. That is not a result about gold. The interpreter counts each input's offsets on its own index, so `ratio(price, series(fred.CPIAUCSL))` at offset *k* divides the price *k* days back by the CPI *k* months back. Its 1,260-bar z-score needed 1,260 monthly CPIs, so it never had a value (#1074). The run gave no return other than the bill rate. The ledger keeps it, under the first rule's own family, since a changed rule hashes to a new family.

The second trial states the thesis without mixing the two indexes. Gold's real price is below where it was 5 years ago when its 5-year return is below CPI's 5-year change:

- Signal: `return(price, window) < return(series(fred.CPIAUCSL), months)`, with `window: 1260` daily bars and `months: 60` monthly CPIs.
- Everything else is as written above.

This compares the real price with its value 5 years back, not with its 5-year mean. So it is a 5-year reversal in real terms, a weaker form of the golden constant. The expected result and the refutation stay as written.

## The result

The test: `scripts/backtest.py gold-real-value`, the second rule, on Yahoo's GLD from 2004-11-19 to 2026-12-01 (5,542 periods), with CPI read as of each date from FRED's vintages, idle cash at the three-month bill rate, and UK tax. The 5-year look-back leaves the book in bills until late 2009.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.981 against the level 0.95, over 1 trial in its family. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over GLD after costs and tax is −0.000336 a period.

| Metric | Strategy, net | GLD bought and held |
| --- | --- | --- |
| Total | +70.5% | +644.9% |
| A year | +2.5% | +9.5% |
| Volatility | 5.9% | 18.3% |
| Sharpe ratio | +0.44 | +0.59 |
| Max drawdown | −19.7% | −45.6% |

Mean gross exposure was 21.5%. Costs were 0.6% of capital over the run, 1% of the Sharpe ratio before costs.

**The thesis did not hold.** It expected a Sharpe ratio at least GLD's, and named a lower one as a refutation: 0.44 is below 0.59, and the excess over GLD is negative. The drawdown was smaller, as expected, but mostly because the book was in bills four-fifths of the time. Gold's real price rose over most 5-year spans in the sample, so the rule was rarely in gold, and it missed most of the rises from 2019 and from 2024.

**Update after #1353:** Trimming the 5-year warm-up span starts the backtest on 2010-01-05 (4,253 periods, 28.1% time in market). The verdict changes from `candidate` to **`rejected`** (net Sharpe +0.39 vs GLD +0.47, DSR 0.937 against 0.95 over 2 trials in its family).

## What it did without

- **The rule in the thesis.** A z-score of the real price against its 5-year mean can't be said until #1074 aligns a monthly series to daily bars. The test used a 5-year change in real terms instead.
- **A long history.** The golden constant is a claim over a century. GLD starts in 2004, and the window takes 5 years of that, so the test covers about 17 years, in which gold mostly rose.
- **The papers.** Only the abstract and summaries of Erb and Harvey (2013) were read.

## Literature issues opened

- Issue #1075: Erb & Harvey (2013), *Financial Analysts Journal*, with its 2020 follow-up.
- Issue #1074, not literature: the interpreter mixes a daily and a monthly input's offsets.
