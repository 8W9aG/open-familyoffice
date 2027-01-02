# The currencies nearest their 52-week high over those furthest from it, weekly

Draw `draw-0102123512`: strategies, explore, FX, weekly. The draw suggested CADUSD, CHFUSD, USDCHF, USDCAD and JPYUSD and the `yahoo-finance` dataset. This thesis was written before any test.

## In brief

- **Claim:** The currencies nearest their 52-week high keep beating those furthest below theirs.
- **Rule:** Each week, hold the two of seven currencies nearest their 52-week high long and the two furthest from it short, at equal weights.
- **Result:** +0.6% a year against bills' +1.9% a year from 2004 to 2026, with a Sharpe of −0.22 and a drawdown of 29%; rejected.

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

## The test

`uv run python scripts/backtest.py fx-52-week-high-sort`, one trial in a new family. Yahoo's inverse quotes of the Canadian dollar and the Swiss franc start in September 2003, and the rule needs a year of bars. So the run is from 7 September 2004 to 30 December 2026, 5,804 daily periods.

## The result

**Rejected.** The numbers come from `backtests/fx-52-week-high-sort.json`. They are after costs and before UK tax.

| Measure | Value |
| --- | --- |
| Return a year | +0.6% |
| Bills' return a year | +1.9% |
| Sharpe ratio over bills | −0.22 |
| Volatility a year | 5.2% |
| Largest drawdown | 28.5% |
| Costs, as a share of capital, over the run | 19.3% |
| Deflated Sharpe ratio | 0.14, against the level 0.95 |
| Beta to the stock market | −0.10 |
| Carhart alpha a year | −0.2%, with a standard error of 0.9% |

**The thesis did not hold.** The mean return is below bills over the whole run, which is the refutation that the thesis states. The Sharpe ratio is below the expected range of 0 to +0.3.

- **Costs aren't the whole cause.** They took about 0.9% of capital a year. Without them the book would have earned about 1.5% a year, still below bills. So the ranking had no edge to pay for.
- **The loss isn't from one period.** The book's mean excess over bills was −2.1% a year to 2009, −0.6% from 2010 to 2017, and −0.9% from 2018.
- **The worst year was 2009.** The sum of its daily excess returns over bills was +11.4% in 2008 and −17.5% in 2009. By the week-end ranks, the book was long the franc in about 90% of the weeks of 2009 and the yen in about half. It was short the pound in about 60% and the New Zealand dollar in about half. A book that is short what fell most can lose in a rebound, as momentum in stocks does.
- **It is close to momentum.** Its daily excess returns have a correlation of 0.53 with `fx-majors-tsmom` and 0.45 with `fx-g10-momentum-1m-sort`. The Carhart loading on stock momentum is +0.06 ± 0.01. So the anchor gives much the same bet as the past return, and both failed.

These splits were made after the test. They describe the result, and no rule here uses them.

**After the source.** The whole run is after the source's sample end, 31 December 2001. The mean excess over bills is −0.004% a day, so the `after the source` check fails. The source ranks US stocks, so this says that its rule doesn't carry over to these currencies. It says nothing about stocks.

## What it did without

- **A wide cross-section.** The source ranks thousands of stocks. This book ranks seven currencies and holds two a side, so one currency's move is a quarter of the book.
- **Minor currencies.** `docs/literature/currency-momentum.md` finds that currency momentum comes from minor currencies with high country risk. The registry has none of them.
- **The source's holding period.** The source holds for six months. This draw is weekly, so the book is ranked again each week.
- **Clean bars.** Yahoo's CHFUSD rose 8.2% on 6 February 2009 and fell 7.3% on the next bar, which the harness flags as a possible bad tick. The bar stays in the run. It was never the highest close of a 252-bar window, so it set no false high for the ranks after it.

## Datasets that would make it better

Under `wanted`: spot and forward rates for about 40 currencies, so that the sort has a wide cross-section and includes the minor currencies.

## Literature issues

None opened. Issue #2698 already asks for the review of George and Hwang (2004), and the other source is reviewed.
