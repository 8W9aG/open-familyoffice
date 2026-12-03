# Commodity ETFs nearest their 52-week high over those furthest from it, daily

Draw `draw-1203085302`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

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
