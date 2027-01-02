# The currencies nearest their 52-week high over those furthest from it, weekly

Draw `draw-0102123512`: strategies, explore, FX, weekly. The draw suggested CADUSD, CHFUSD, USDCHF, USDCAD and JPYUSD and the `yahoo-finance` dataset. This thesis was written before any test.

## The claim

Among seven currencies quoted in US dollars, the two nearest their 52-week high beat the two furthest below theirs over the next weeks. So a book that is long the first two and short the last two earns more than bills.

## The mechanism

The 52-week high is an anchor that every chart shows. George and Hwang (2004) argue that traders who see a price near its high doubt that it can go higher. They sell on good news, so the price takes in the news too slowly. Traders who see a price far below its high are slow to sell on bad news. When the news is fully in the price, the first asset rises further and the second falls further. The traders who use the old high as a target lose to the rule.

Currencies may suit the idea. Companies and funds set hedges and orders at past highs and lows. But these pairs are the most liquid in the world, so the error should be small.

The rule isn't the past return under another name. Two currencies with the same return over a year can be at different distances from their highs, because one of them rose and then fell. `fx-g10-momentum-1m-sort` ranks the same seven currencies on last month's return, and `fx-majors-tsmom` follows each pair's own one-year return. Both were rejected. No unit here ranks currencies on the anchor.

## The sources

- **George and Hwang (2004),** "The 52-week high and momentum investing", *Journal of Finance* 59(5), 2145–2176. This is the main source. Its tables cover US stocks from July 1963 to December 2001, as issue #2698 records, so its sample end is 2001-12-31. It was published in 2004. It was not read here, and #2698 asks for its review. It holds the top and bottom 30% for six months.
- **Menkhoff, Sarno, Schmeling and Schrimpf (2012),** `docs/literature/currency-momentum.md`. Currency momentum on developed currencies is close to zero after costs. This is the reason to expect little.

All of this unit's data comes after the source's sample end and, apart from its first months, after its publication. So the whole run is out of the source's sample. But it is also another market, so a failure here doesn't refute the source on stocks.

## What the dependency graph says

The thesis uses no edge. Section 4 of the reports on AUDUSD, CADUSD and EURUSD says that the latest build has no usable edge into any of the three. The other four currencies have no report under the ticker that this unit holds. So the graph neither supports the thesis nor opposes it.

## The exact rule

- **Tickers:** EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD. Each is a currency's price in dollars, so a rank compares currencies, and the dollar's own move mostly cancels.
- **Score:** the last close over the highest close of the last 252 weekday bars. Weekend bars are left out.
- **Sizing:** long the two highest scores and short the two lowest, at equal weights and a gross of 1. Two of seven is close to the source's 30%.
- **Rebalance:** at the first bar of each ISO week. A weight within 10% of its target isn't traded (`buffer: 0.10`), the same as in `fx-dollar-two-year-yield-trend`.
- **Carry and costs:** each pair earns or pays its short-rate gap, and each trade pays the spread and commission. Idle cash earns the bill rate.
- **Benchmark:** bills, because the book is long-short.
- **Parameters:** `lookback: 252`, `holdings: 2`, `buffer: 0.10`. The source, the number of currencies and an earlier unit fix them. None is tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills from 0 to +0.3, and a verdict of rejected, because the edge on liquid currencies should be small.

Refuted: a mean return after costs that isn't above bills over the whole run.
