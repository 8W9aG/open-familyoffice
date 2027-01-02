# Commodity ETFs nearest their 52-week high over those furthest from it, daily

Draw `draw-1203085302`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** A commodity near its 52-week high keeps beating one far below its own 52-week high.
- **Rule:** Each day, hold long the one of DBA, DBB, DBE, GLD and SLV nearest its 52-week high and short the one furthest from it, half the book each.
- **Result:** Sharpe -0.21 and -2.9% a year, against bills' +1.6% a year, from 2007 to 2026, with a drawdown of 73%; rejected.

## The claim

A commodity whose price is near its 52-week high tends to keep outperforming one whose price is far below its own 52-week high. So, each day, hold long the commodity ETF of five that is nearest its 52-week high, and hold short the one that is furthest from it. The long-short book earns more than bills.

## The mechanism

The 52-week high is an anchor. Traders who see a price near its high doubt that it can go higher, so they sell good news too early and the price under-reacts. A price far below its high under-reacts to bad news in the same way. When the news is fully priced in, the near-high asset rises further and the far-from-high asset falls further (George and Hwang, 2004). In commodities, the CFTC positions show the same anchor: trading is moderated at the 52-week high. The ones who lose to the rule are the traders who sell a rise early at the anchor and buy a fall early, hoping for a return to the old high.

## The sources

- Zhang, H. and Urquhart, A. (2020). Do momentum and reversal strategies work in commodity futures? A comprehensive study. *Review of Behavioral Finance*, 12(4), 375–409. doi:10.1108/rbf-05-2019-0067. The main source. Its sample is 29 S&P GSCI commodity futures from 1 January 1979 to 31 October 2017: the sample end is **2017-10-31**. It was published online on **2020-04-21** (accepted 25 November 2019, issue 15 October 2020), as White Rose Research Online's record states. Its George and Hwang strategy ranks each commodity at each month's end on its nearness ratio, the price over the highest price of the past J months, holds the top 30% long and the bottom 30% short, equally weighted, for the next K months. The paper finds momentum profits, not reversals, across its 189 formation-holding windows, and its Figure 2 shows the GH strategy with the largest average monthly return in the full sample. The read was of the accepted manuscript.
- Bianchi, R. J., Drew, M. E. and Fan, J. H. (2016). Commodities momentum: A behavioral perspective. *Journal of Banking & Finance*, 72, 133–150. Only the abstract was read: a 52-week high and low momentum proxy explains much of conventional commodity momentum, and the 52-week high strategy is profitable after transaction costs.
- George, T. J. and Hwang, C.-Y. (2004). The 52-week high and momentum investing. *Journal of Finance*, 59(5), 2145–2176. The equity original. Not read here.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver), the five commodity sectors that the registry prices with no futures roll.
- Horizon: daily. The source ranks at each month's end and holds for K months, so this tests the same ranking checked each day.
- Score: the nearness ratio, the close over the highest close of the last `lookback: 252` daily bars (about 52 weeks, J = 12 months). The grammar has `min` but no `max`, so the high is written as −min(−price): `ratio(difference($zero, price), min(difference($zero, price), lookback))`, with `zero: 0`. That is exactly price / max(price over the window).
- Sizing: `side: long_short`, `top: 1`, equal weights. The top 30% and the bottom 30% of five commodities are 1.5 each, so the rule holds one long and one short, half the book each.
- Benchmark: `cash`, because the book is long-short and has no net exposure to commodities.

## The result expected, and what refutes it

Expected: a long-short book with a mean return above bills, a Sharpe ratio near +0.3 to +0.5, and a small correlation with the five ETFs held long. With only five assets, one per side, the book is noisy, and a candidate verdict is unlikely.

Refuted: a mean excess return over bills at or below 0 over the whole sample, or at or below 0 after the source's sample end of 31 October 2017.

## The test

`uv run python scripts/backtest.py commodity-etf-52-week-high`, one trial, on Yahoo's daily bars from 2 May 2007 to 2 December 2026 (4,929 days). The record is `backtests/commodity-etf-52-week-high.json`.

## The result

**Rejected.** After costs, the book lost 2.5% a year with a volatility of 16%, a Sharpe ratio of -0.18 and a drawdown of 69%. Bills earned +1.6% a year over the same span. Its mean gross exposure was 100%, and it was always in the market. The deflated Sharpe ratio is 0.22 against the level of 0.95, and StepM doesn't reject a zero alpha. Costs took 121% of its Sharpe ratio before costs: before costs the book was barely above 0, and a daily turnover of 16% took the rest.

**The thesis didn't hold.** Its mean excess over bills is below 0 over the whole sample, which is the refutation that the thesis states.

**After the source.** The backtest splits at the source's sample end, 31 October 2017. Before it, over 2,646 days, the Sharpe ratio is -0.23. After it, over 2,283 days, it is +0.08, but the mean excess over bills is still below 0 (-0.005% a day). So the edge doesn't hold after the source's date either, though the book lost less.

## What it had to do without

- **Five assets, not 29.** The source ranks 29 commodity futures and holds the top and bottom 30%, about nine each side. Five sector ETFs give one long and one short, so a single sector's run decides the book. Large one-day moves hit one leg whole, such as SLV's -29% bar on 30 January 2026, which the harness flags as a possible bad tick, and DBE's -14% on 9 March 2020.
- **ETFs, not futures.** The DB funds roll their futures on their own optimum-yield rule, and GLD and SLV hold bullion, so the returns are not the futures' returns that the source ranks. The DB funds start in 2007, so the sample has no data before the financial crisis.
- **Daily, not monthly.** The source ranks at each month's end and holds for K months. The daily check churns the book when two ETFs are near the same nearness, and the costs show it.
- **Shorts.** Shorting the ETFs pays a default borrow fee of 0.20% a year, not each fund's own rate, and the tax rules here don't cover shorts, so the result is before tax.

## Datasets that would make it better

Under `wanted`: back-adjusted continuous futures with expired contracts from Norgate Data, for the source's 29 commodities from 1979. That gives a cross-section large enough for the source's 30% portfolios and a sample that covers the source's own span.

## Literature issues opened

- Issue #1620: Zhang and Urquhart (2020), the main source.
- Issue #1621: Bianchi, Drew and Fan (2016), of which only the abstract was read.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.91% | -2.82% |
| Sharpe ratio, net | -0.280 | -0.206 |
| Maximum drawdown | -75.9% | -72.3% |
| Costs, of capital | 144.9% | 137.3% |
| Deflated Sharpe ratio | 0.107 | 0.180 |

The verdict does not change.
