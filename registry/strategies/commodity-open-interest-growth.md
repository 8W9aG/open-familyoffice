# Commodity ETFs while futures open interest grows faster than usual

## In brief

- **Claim:** Commodity futures earn more after their open interest has grown faster than usual.
- **Rule:** Each quarter, hold DBA, DBE, DBB and SLV in equal shares while the 52-report growth of open interest in eight commodity futures is above its five-year mean, and bills while it is not.
- **Result:** Sharpe +0.35 against the benchmark's +0.22 from 2006 to 2026, with a drawdown of 32% against 63%; rejected.

## The claim

Commodity futures earn more in the months after their open interest has grown faster than usual, and less after it has grown slower. So a basket of commodity ETFs held only while the open interest of commodity futures grows faster than its usual rate should earn more for each unit of risk than the basket held all the time.

## The mechanism

Hong and Yogo (2012) read open interest as a measure of the hedging demand and the activity in the commodity markets. When producers and users expect more activity, more of them hedge, and open interest grows before prices and economic data show the change. Prices adjust slowly to this information, because the futures' price is set by the hedgers and the speculators who take the other side, and the speculators' capital is limited. So a rise in open interest comes before higher returns. The ones who lose are the holders who sell the futures when the demand to hedge is about to increase prices, and the speculators who are short when the hedgers' demand grows.

## Sources

- **Main source:** Hong, H. and Yogo, M. (2012), "What does futures market interest tell us about the macroeconomy and asset prices?", *Journal of Financial Economics* 105(3), 473–490. NBER Working Paper 16712 (January 2011). Its commodity sample is 1965:1–2008:12, so its sample end is 31 December 2008. The journal issue is of 2012, and the paper gives no exact day.
  - The predictor: "we first compute the dollar open interest for each commodity as the spot price times the number of futures contracts outstanding. We then aggregate dollar open interest within each of the four sectors and compute its monthly growth rate. Finally, we compute the aggregate growth rate of open interest as an equally weighted average of the growth rate for each of the four sectors." They smooth it as "a 12-month geometric average".
  - The result: with the short rate, the yield spread and the basis in the regression, "Commodity market interest enters with a coefficient of 0.72 and a t-statistic of 2.47", that is +0.72 percentage points of monthly expected return for each standard deviation of the predictor. The R² goes from 2.48% to 4.81%. Past commodity returns (momentum) enter with a t-statistic of only 1.27.

## The rule

- **Tickers held:** DBA (agriculture), DBE (energy), DBB (industrial metals) and SLV (silver), in equal shares. They are four of the sectors that the predictor reads, and they hold futures with their real roll costs.
- **The predictor:** the 52-report growth of the open interest, in contracts, of each of the eight futures that the CFTC's legacy Commitments of Traders report gives (`cftc-cot`, `legacy.<ticker>`, `open_interest`): CL, LE, GC, SI, HG, ZC, ZW and ZS. Within a sector, the growths are averaged: metals (GC, SI, HG) and grains (ZC, ZW, ZS). The four sectors (energy CL, livestock LE, metals, grains) are added in equal weights, as in the source. Each report is read only from its release.
- **The gate:** at the start of each quarter, hold the four ETFs in equal shares while the predictor is above its mean of the last 260 reports (five years), and three-month bills while it is not.
- **Parameters:** `year: 52` reports, `history: 260` reports, `three: 3`.
- **Deviations from the source:**
  - It counts contracts, not dollars. Dollar open interest is contracts times price, so its growth also holds the past price change, which the source tests apart as momentum. The count of contracts holds only the change in the interest.
  - It reads eight futures, not the source's broad cross-section, and it averages the growths in a sector, not the sum of the dollar values.
  - It uses a sign on a deviation from a trailing mean in place of a regression. The source's coefficients are on the standardized predictor, so the predictor above its mean is the half of the time with the higher expected return.
- **The benchmark:** 1/N of the four ETFs, bought and held.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above the benchmark's, with a smaller drawdown, because the gate should be out of the basket after the open interest stops growing, as in 2008 and 2014. The mean excess over the benchmark after 31 December 2008 should be above 0.
- **Refuted:** a Sharpe ratio no better than the benchmark's, or an excess after 2008 that is not above 0. The whole ETF sample (from 2007) is nearly all after the source's sample end, so this test is nearly all out of sample.

## The test

`uv run python scripts/backtest.py commodity-open-interest-growth`, one trial, on daily bars from 5 July 2006 to 2 December 2026 (5,136 bars). The record is `backtests/commodity-open-interest-growth.json`.

| | The rule, net | Benchmark (buy and hold of the four) | 1/N |
| --- | --- | --- | --- |
| Return a year | +5.4% | +6.3% | +3.4% |
| Volatility | 11.7% | 33.3% | |
| Sharpe ratio | +0.36 | +0.30 | +0.27 |
| Maximum drawdown | −31.9% | −76.3% | −66.6% |

The rule was in the market 44% of the time. Its costs were 0.08% a year, because the gate changes only a few times in 20 years.

**Verdict: rejected.** Three checks failed:

- The deflated Sharpe ratio is 0.947, just under the level of 0.95, with one trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over the benchmark after costs and tax is −0.026% a day. The rule is out of the basket more than half of the time, so it earns less than the basket in total, although it earns more for each unit of risk.

**After the source.** The whole test except its first 30 months is after the source's sample end (31 December 2008). After that date, the rule's Sharpe ratio is +0.52 against the benchmark's +0.39 in the harness's split, but its mean excess is −0.028% a day. So the risk-adjusted part of the edge held out of sample, and the excess return did not.

**Did the thesis hold?** Partly. The rule kept a better Sharpe ratio than the basket and less than half of its drawdown, which agrees with a gate that is out of the basket in the bad years. But the thesis expected an excess over the benchmark, and there was none, and the test cannot tell the gate from a plain cut of the basket's risk with this short a sample. As the record stands, the thesis is not shown.

## What it had to do without

- **Eight futures, not a broad cross-section.** The `cftc-cot` dataset keeps eight commodity futures. Energy is crude oil alone, and livestock is live cattle alone, so one contract's change, such as a change of the margin or the contract size, moves a quarter of the predictor.
- **Contracts, not dollars.** The rule counts contracts. The source's dollar open interest also holds the change of price.
- **Four ETFs from 2006 and 2007.** The test has 20 years, and the source's 44 years are all before it except 2006 to 2008. DBA, DBE and DBB list from January 2007, so the buy-and-hold benchmark holds only SLV for its first months.

## Wanted

More of the CFTC's commodity futures in `cftc-cot`, which is free, and back-adjusted futures with their open interest from Norgate, for dollar open interest. Both are under `wanted` in the YAML.

## Literature

- Hong and Yogo (2012), in issue #1792.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.34% | +5.36% |
| Sharpe ratio, net | +0.350 | +0.351 |
| Maximum drawdown | -31.9% | -31.9% |
| Costs, of capital | 9.7% | 8.8% |
| Deflated Sharpe ratio | 0.936 | 0.937 |

The verdict does not change.
