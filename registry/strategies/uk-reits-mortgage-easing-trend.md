# UK property companies while mortgage rates are not rising and their own trend is up

Draw `draw-1228013536`: an explore draw for a quarterly strategy in real estate. This thesis was written before any test.

## The claim

Hold a UK property company only while two things are true. Its price rose over the last 12 months, and UK banks do not charge more for a new mortgage than six months ago. Hold three-month Treasury bills otherwise. The rule earns a higher Sharpe ratio than the same companies held, with a much smaller drawdown.

## The mechanism

A property company borrows against its buildings, and the buildings are priced on what the next buyer can borrow. When lenders raise their rates, buyers offer less. Appraisers value the buildings only once or twice a year and lean on past sales, so the loss reaches the reported asset values over several quarters. The rate that banks quote for a two-year fixed mortgage holds both the market's path for Bank Rate and the bank's own margin. So it measures the supply of property credit better than a gilt yield does.

The rate alone is not enough. [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md) finds that REITs did worst when yields fell in a recession. The rule needs a second signal for that state, and that page asks for a market-priced one. The share's own 12-month return is the simplest.

The ones who lose are holders who trust the reported asset value and sell late, and those who buy a falling share because rates were cut.

**The reasons for doubt.**

- The two rate rules on `VNQ` in this repository (`vnq-real-yield` and its relatives) were rejected. REITs often rise while rates rise, because growth is good. This rule sits in bills then.
- A mortgage to a household is not a loan to a company. The rate is a proxy.
- Each purchase pays the UK's stamp duty of 0.5%. A rule that trades often pays it often.

## The sources

- [Moskowitz, Ooi and Pedersen (2012)](../../docs/literature/time-series-momentum.md) is the main source: an asset's own 12-month return predicts its next month. The sample ends in 2009, and the paper was published in 2012. It tests futures, not shares, and holds for one month, not a quarter.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): falling yields help REITs only outside recessions. It is a trade body's post on US REITs, with overlapping windows.
- [Banati et al. (2015)](../../docs/literature/reit-interest-rate-risk.md): US REITs have a positive bond beta beside a large equity beta. It tests the same month only, so it does not support a forecast.

The mechanism's step on appraisals is my own reasoning, and no source here tests it. I also know the broad history: UK property shares fell very far in 2007 to 2009, and again in 2022. So the backtest is not out of sample.

## What the dependency graph says

`LAND.L` and `BLND.L` were registered on 2026-12-27 (#4569). They have no research report, and the draw suggests no edge. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Tickers:** `LAND.L` (Land Securities) and `BLND.L` (British Land), the two diversified UK property companies with prices here from 1993. `SGRO.L` is left out because it is now a warehouse company whose rise is known. Both were chosen in 2026, so the set is survivor-biased. The benchmark holds the same two, so it has the same bias.
- **Horizon:** quarterly, on daily bars.
- **Signal series:** `IUMBV34` from the Bank of England, the quoted rate of a two-year fixed mortgage at 75% of the home's price. It is monthly from January 1995, and is read as known at each bar.
- **Condition, for each company:** `return(price, 252) > 0`, and the rate is at or below its value 6 months before.
- **Sizing:** equal shares of the companies that pass, long only. One company alone gets the whole book. With none, bills.
- **Benchmark:** the two companies in equal shares, bought and held, and `1/N`.

The lookbacks are 12 months, from the main source, and six months, chosen before the test. No other value is tried.

## The result expected, and what refutes it

Expected: invested a third to a half of the time, out for most of 2007 to 2009 and all of 2022 to 2023, and a drawdown under half of the benchmark's.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the two companies held.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- Among the quarters after a positive 12-month return, the companies earn no more when the mortgage rate was not rising than when it was. The rate then adds nothing to the trend.
