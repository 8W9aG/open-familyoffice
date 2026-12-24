---
ticker: XTZ-USD
written: 2026-12-17T09:24:35Z
quarter: 2026Q4
data_through: 2026-12-16
driver: ""
summary: >-
  Tezos against the US dollar on Coinbase Exchange, a regulated US venue, with daily bars from
  2019-08-06. It moves with Bitcoin at a beta of about one, but it has lost 98% from its peak of
  2021-10-03 and has not recovered, and the dollar volume of its median day has fallen by more than
  nine tenths since 2020. Our data show only its price and volume on one venue, so this report can
  describe the coin's fall but cannot explain it.
sources:
  - "Registry dataset coinbase-exchange, series XTZ-USD (daily candles, 2019-08-06 to 2026-12-16; registry/datasets/coinbase-exchange.yaml)"
  - "Registry dataset coinbase-exchange, series BTC-USD (daily candles, for the ratio of XTZ-USD to BTC-USD)"
  - "Registry dataset gdelt (no XTZ-USD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/XTZ-USD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - scripts/ticker_profile.py
  - scripts/ticker_news.py
---

## 1. What it is

`XTZ-USD` is the price of Tezos, a crypto coin, in US dollars, on Coinbase Exchange (`registry/tickers/XTZ-USD.yaml`). The registry marks the venue as regulated. `registry/datasets/coinbase-exchange.yaml` says what that means here. Coinbase holds New York's BitLicense and US state money-transmitter licences. It is registered with the UK's FCA for anti-money-laundering, and it has a MiCA licence in the EU. It is not a securities or futures exchange. The prices are Coinbase's own trades, not an average over other exchanges.

This report gives no facts about the Tezos protocol itself: how it makes new coins, who holds them, or how it is governed. In an unattended run the report can use only the repo's files and registered datasets, and none of them describe the protocol. A renewal in an interactive run should add those facts, with their sources.

**Hours and liquidity.** The coin trades all day, every day, so its daily bars have seven days a week. The median day of the last 365 in our copy traded about $227,000 of XTZ-USD on Coinbase. The median day of 2020 traded about $6.3 million. That is a fall of more than 96% in the dollar volume of a typical day.

**Costs.** The fee model is `coinbase-advanced-us` (`open_familyoffice/costs/costs.py`): 0.50% of the fill's value for a maker and 0.90% for a taker. That is the Intro tier, under $10,000 of volume in 30 days. The model's figures come from a search extract of Coinbase's fee page, not from the page itself. The ticker has no quoted spread in the registry, so the harness estimates the spread from each bar's range. A round trip as a taker costs 1.8% in fees alone, before the spread.

**Tax (`open_familyoffice/costs/tax.py`).** The coin pays no income, so all of a holder's return is a gain. The model treats a sale of XTZ-USD like a sale of any other asset under each of its five regimes. The UK matches same-day buys first, then buys in the next 30 days, then the pool's average cost. The US, Australia and New Zealand match first in, first out. The US model applies its 30-day wash-sale rule to every trade, and its long-term rate after more than a year. Australia discounts a gain held at least 12 months by 50%. The UAE regime charges no tax. The model doesn't check whether each country's law taxes a coin like a share. This report has no source that says.

## 2. Who runs it

A coin has no chief executive, chief financial officer or chair, and no fund manager or index provider. The market that our data come from is Coinbase Exchange, which section 1 describes from `registry/datasets/coinbase-exchange.yaml`. Coinbase chooses which coins it lists and when it stops a product. The registry has no source that names the people or the bodies that develop or govern the Tezos protocol, so this report names none.

## 3. The data

**Source.** One registered source: `coinbase-exchange`, symbol XTZ-USD, with daily candles from 2019-08-06 and hourly candles in the same span. The numbers block reads 2,690 daily bars to 2026-12-16 with no gap longer than one day. No day in our copy has zero volume.

**Known faults.**

- **Survivorship:** our copy starts on Coinbase's first day of the product, 2019-08-06. The coin traded on other exchanges before then, so our copy can't show its earlier history. Coinbase keeps the candles of products it has stopped, so the dataset doesn't drop dead coins. But its universe is the coins Coinbase chose to list, which is far smaller than the whole market (`registry/datasets/coinbase-exchange.yaml`, [crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)).
- **One venue:** the prices are Coinbase's trades only. That avoids the wash trading of unregulated exchanges ([crypto-wash-trading](../literature/crypto-wash-trading.md)), but on a thin day one venue's close can differ from the wider market's.
- **Bad prints:** the pull drops a candle whose close is more than twice, or less than half, both of its neighbours' closes. It does so only when those two closes agree within 10% (#1698). The two largest daily rises in our copy are +48% on 2024-11-18 and +48% on 2025-07-19. Each held for days after, on volumes many times the days before, so they are real moves and not bad prints.
- **Timestamps:** each daily candle starts at 00:00 UTC. A daily bar of a US stock ends at 16:00 New York. So a correlation of daily returns against `SPY` matches days that end about four or five hours apart.

**What our copy can't show.** The staking yield that a holder of the coin can earn. The supply of coins and its growth. On-chain activity. Prices on other venues, and prices before 2019-08-06. A strategy that wants them would record them under `wanted`. A free source of on-chain data and supply would let a renewal say whether the fall in price came with a fall in use.

## 4. How it behaves

**Span, return and risk.** The numbers block covers 2019-08-06 to 2026-12-16, 2,689 daily returns. The annual return is −25.47% and the annual volatility is 100.92%. The Sharpe ratio over three-month bills is +0.18 ± 0.37. It is positive even though the coin lost money. With a volatility of about 100%, the mean daily return is far above the compound one. The coin closed at $1.49 on its first day and at $0.1712 on 2026-12-16.

**Largest loss.** 98.03%, from the peak close of $8.70 on 2021-10-03 to the last bar, unrecovered. The close of 2026-12-16 is the lowest in our copy. The fall has been in steps. These are the calendar years from the store, to date in 2026:

| Year | Return |
| --- | ---: |
| 2020 | +49.5% |
| 2021 | +115.7% |
| 2022 | −83.5% |
| 2023 | +40.8% |
| 2024 | +27.3% |
| 2025 | −61.4% |
| 2026 | −65.4% |

**Against Bitcoin.** The correlation with `BTC-USD` is 0.618 on 2,689 days, and the beta is 1.03 ± 0.04. So on a typical day XTZ-USD moves about as much as Bitcoin. But over the span it lost most of its value against Bitcoin. One XTZ bought about 0.000113 BTC on 2019-08-07 and 0.000180 BTC at the peak on 2021-10-03. On 2026-12-16 it bought 0.0000039 BTC. The coin's fall is mostly its own, on top of the market's.

**Shape of returns.** Skew is +0.67 and kurtosis is 14.19, against 3 for a normal distribution. The Hill tail exponents are 3.19 ± 0.28 for losses and 2.17 ± 0.19 for gains. So the right tail is the heavier, with rare days of very large rises. The two largest rises (+48% on 2024-11-18 and 2025-07-19) are larger than the largest fall. That fall was −46% on 2020-03-12, a day that `SPY` fell 9.6% in our copy.

**Autocorrelation.** The raw autocorrelation at lag 1 is −0.086, against a Bartlett standard error of 0.019. So a large day tends to reverse a little the next day. The autocorrelation of absolute returns is 0.234 at lag 1 and 0.089 at lag 21, so calm and wild spells last for weeks.

**Calendar.** Friday (+0.497%, SE 0.277%) and Saturday (+0.523%, SE 0.254%) have the highest mean days, and Sunday (−0.359%, SE 0.224%) the lowest. June has the lowest mean month (−0.646%, SE 0.310%). With seven days and twelve months tested, a gap of two standard errors is what chance gives somewhere. Treat them as descriptions.

**Market conditions.** In the numbers block's conditions from `VIXCLS` and `T10Y2Y`, condition 2 holds 76.2% of days with a mean of +0.040%. Conditions 3 and 4 together hold 3.9% of days, with means of −1.345% and −1.042%. But they have only 41 and 64 days, so the standard errors are 0.897% and 1.194%.

**Against other assets.** Correlation 0.346 with `SPY` (beta 1.53 ± 0.17), 0.122 with `AGG`, and 0.101 with `GLD`, on 1,851 days that all of them traded.

**Dependency graph.** The latest build has no usable edge into or out of XTZ-USD.

**The largest moves and their regimes.**

- **March 2020:** −46% on 2020-03-12 and +32% on 2020-03-13. `SPY` fell 9.6% on 2020-03-12 in our copy, so the fall was market-wide.
- **2021:** the coin rose to its peak in the crypto boom, with falls of 37% on 2021-05-19 and 21% on 2021-09-07 along the way.
- **2022:** −83.5% in the year, in the crypto market's fall. The worst day of the year was −21% on 2022-05-09.
- **Late 2024 and mid 2025:** two days of +48%, 2024-11-18 and 2025-07-19, each on a volume many times the day before. Our data don't say what news came with them.
- **2025 and 2026:** −61.4% and −65.4%, against a fall in `BTC-USD` of 64.7% from its peak close on 2025-10-06 to 2026-12-16.

## 5. What drives it

Our data can say how the coin moved but not why. The registry holds no source on the Tezos protocol, its supply or its users. So this section gives the drivers that the project's reviews find for crypto coins in general.

- **The crypto market.** A beta of 1.03 to `BTC-USD` and a correlation of 0.618 make the market the largest single driver of a day's move. Liu, Tsyvinski and Wu find that three factors explain the returns of crypto long-short strategies: the market, size and three-week momentum. Momentum works only in the larger coins ([crypto-risk-factors](../literature/crypto-risk-factors.md)). XTZ-USD's fall in dollar volume makes it a smaller coin on Coinbase than it was in 2020.
- **Volatility after gains.** Baur and Dimpfl find that gains raise a coin's volatility by more than losses do in most coins, unlike stocks ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)). XTZ-USD's heavier right tail and positive skew fit that pattern, but this report doesn't test it.
- **Calm coins.** Kaya and Mostowfi find that equal-weighted portfolios of the calmest liquid coins earn more for their risk ([kaya-mostowfi-low-volatility-crypto](../literature/kaya-mostowfi-low-volatility-crypto.md)). A beta of 1.03 with a correlation of 0.618 puts XTZ-USD's volatility at about 1.7 times Bitcoin's, so it is seldom among the calm coins.
- **Dead coins.** Ammann and others find that a third of coins traded from 2014 to 2021 were delisted, most at a total loss ([crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)). A coin whose price and volume both fall for years is the kind of coin that the paper's delisted coins were before they died.

No source that this section needs is missing from `docs/literature/`, so this report opens no literature issue. A renewal in an interactive run should look for a source on proof-of-stake coins and their staking yields, and open a literature issue for it.

## 6. What the project knows

No strategy or portfolio holds XTZ-USD alone. It is one of the coins in each of these strategies. The Sharpe ratios are each strategy's net Sharpe and its 1/N benchmark's, from `backtests/<id>.json`.

| Strategy | Verdict | Span | Sharpe, net | Sharpe, 1/N |
| --- | --- | --- | ---: | ---: |
| `crypto-low-volatility-monthly` | candidate | 2016 to 2026 | +1.20 | +0.64 |
| `crypto-low-skewness-quarterly` | candidate | 2016 to 2026 | +0.84 | +0.62 |
| `crypto-risk-parity-quarterly` | candidate | 2016 to 2026 | +0.73 | +0.61 |
| `crypto-52-week-high-monthly` | candidate | 2016 to 2026 | +0.70 | +0.61 |
| `crypto-reversal-quarterly` | candidate | 2016 to 2026 | +0.67 | +0.62 |
| `crypto-beat-bitcoin-quarterly` | candidate | 2016 to 2026 | +0.66 | +0.62 |
| `crypto-max-momentum-monthly` | candidate | 2015 to 2026 | +0.51 | +0.68 |
| `crypto-low-volatility-12m` | rejected | 2017 to 2026 | +0.74 | +0.61 |
| `crypto-frog-in-the-pan-quarterly` | rejected | 2016 to 2026 | +0.48 | +0.61 |
| `crypto-same-month-net-of-year` | rejected | 2016 to 2026 | +0.40 | +0.61 |
| `crypto-same-month-seasonal` | rejected | 2016 to 2026 | +0.31 | +0.61 |
| `crypto-fomo-week-skip` | rejected | 2017 to 2026 | +0.31 | +0.20 |
| `crypto-low-volatility-12m-stop` | rejected | 2017 to 2026 | +0.18 | +0.61 |
| `crypto-momentum-cross-section-3w` | rejected | 2015 to 2026 | +0.10 | +0.67 |
| `crypto-altcoin-rally-band-hourly` | rejected | 2019 to 2026 | −0.03 | −0.13 |
| `crypto-altcoins-btc-calm-weekly` | rejected | 2017 to 2026 | −0.20 | +0.21 |
| `crypto-btc-leads-laggards-weekly` | rejected | 2016 to 2026 | −0.44 | +0.58 |

Most of these strategies share one universe (`crypto-momentum-cross-section-3w`). It holds the 14 coins that traded on Coinbase in US dollars in the 300 days to 2019-12-31, dead ones too, less stablecoins and XRP. XTZ-USD entered that universe because its Coinbase product started in August 2019.

**Earlier draws.**

- `draw-1209195545` (PR #2419) built `crypto-low-volatility-monthly`, which holds the four calmest of the 14 coins each month. It is a candidate.
- `draw-1209223708` (PR #2448) built `crypto-max-momentum-monthly`, which holds the four coins with the largest one-day rise of the last month. It is a candidate, but its Sharpe ratio is below its 1/N benchmark's and its drawdown was 99%.
- `draw-1216211828` (PR #3300) built `crypto-altcoin-rally-band-hourly`, the only unit that holds XTZ-USD as one of only four coins. It held each of XRP, XTZ, EOS and FIL after a three-week rise of more than 20%. Its verdict is rejected, with a Sharpe ratio of −0.03 against buy and hold's +0.32 from 2019 to 2026. The write-up notes that XTZ-USD's history starts in August 2019, so the hourly test is short.

This is the first research report on XTZ-USD, and the first on any coin in `docs/tickers/`.

## 7. This quarter

### The quarter's news

This report gives no dated news for the quarter. An unattended run can't read external pages, and `gdelt` has no XTZ-USD series (`scripts/ticker_news.py XTZ-USD`: "`gdelt` has no mention of this ticker"). So the quarter's sentiment is not applicable, and the report can say only how the price moved.

From the store: XTZ-USD closed at $0.3163 on 2026-09-30, $0.2539 on 2026-10-31, $0.2277 on 2026-11-30 and $0.1712 on 2026-12-16. That is a fall of 45.9% in the quarter to date, and the last close is the lowest in our copy. `BTC-USD` fell 47.4% in the same span, from $83,556 to $43,982. So in this quarter the coin fell with the market, and by about as much, which fits a beta near one. The coin's own fall against Bitcoin came before this quarter.

### Ahead

The report knows of no scheduled event for XTZ-USD from 2026-12-16 to the end of 2027Q1: a coin has no earnings, rebalances or contract rolls. The risk that matters is on the venue.

**Delisting risk:** on 2026-11-30 Coinbase listed 847 products, and 348 of them were stopped. Of its 502 coins, 98 had no live product left (`registry/datasets/coinbase-exchange.yaml`). XTZ-USD's dollar volume on a median day has fallen from about $6.3 million in 2020 to about $227,000 in the last year. If Coinbase stops the product, a strategy that holds the coin can't sell it on the venue that our data come from. The dataset keeps the dead product's bars to its last trade and marks it `Delisted` (#935), so a backtest still sees the end.

## 8. Ideas

Each idea comes from a description in this report, so it is in-sample to `data_through`. A strategy built from one counts as a trial in its family, and cites this report and `data_through: 2026-12-16`. The harness judges it on the span after that date (#1342).

- **A liquidity floor for the altcoin universe.** Drop a coin from the 14-coin universe when its median daily dollar volume over 90 days falls below a fixed share of the universe's median. Hold bills in its place until it recovers. Source: this report's fall in XTZ-USD's volume, and Ammann and others on coins that die at a total loss ([crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)). Test: rerun `crypto-low-volatility-monthly` and `crypto-risk-parity-quarterly` with the floor as new members of their families. The idea is refuted if neither member's Sharpe ratio, net of costs, beats its parent's after 2026-12-16, or if the floor changes no holding. `data_through: 2026-12-16`.
- **Hold an altcoin only when it is beating Bitcoin.** Hold XTZ-USD (or each coin of the 14) only while its return against `BTC-USD` over the last three weeks is positive, else hold `BTC-USD`. Source: three-week momentum in the larger coins ([crypto-risk-factors](../literature/crypto-risk-factors.md)), and XTZ-USD's beta of 1.03 with a long fall against Bitcoin. Test: against an equal mix of the coin and `BTC-USD`, held, after taker fees of 0.90% a side. Refuted if the rule's Sharpe ratio after 2026-12-16 is not above the mix's. `crypto-momentum-cross-section-3w`, which ranks coins against each other over three weeks, was rejected, so this idea should count in that family. `data_through: 2026-12-16`.
- **Fade the next day after a large move.** The lag-1 autocorrelation is −0.086 against a standard error of 0.019. Hold XTZ-USD for one day after a day it fell by more than two of its recent daily standard deviations, else bills. Source: this report's numbers block only. No review in `docs/literature/` supports it, so a strategy should first open a literature issue on short-term reversal in crypto. Test: against holding the coin, after taker fees. Refuted if the Sharpe ratio after 2026-12-16 is not above the coin's, or if fees eat the mean of the trading days. `data_through: 2026-12-16`.
- **Scale the coin by its own recent volatility.** The autocorrelation of absolute returns is 0.234 at lag 1 and 0.089 at lag 21, so the recent volatility forecasts the next weeks'. Hold XTZ-USD at a weight that targets a fixed annual volatility, capped at one. Source: Baur and Dimpfl on volatility after gains ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)). Test: against holding the coin. Refuted if the volatility-scaled holding's drawdown after 2026-12-16 is not smaller and its Sharpe ratio not at least equal. `data_through: 2026-12-16`.
