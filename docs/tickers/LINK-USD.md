---
ticker: LINK-USD
written: 2026-12-24T07:42:32Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  Chainlink against the US dollar on Coinbase Exchange, a regulated US venue, with daily bars from
  2019-06-27. It moves with Bitcoin at a beta of about 1.1, but it peaked against Bitcoin in August
  2020 and in dollars in May 2021, and it has recovered neither peak. Our data show only its price
  and volume on one venue, so this report can describe its moves but not explain them.
sources:
  - "Registry dataset coinbase-exchange, series LINK-USD (daily candles, 2019-06-27 to 2026-12-23; registry/datasets/coinbase-exchange.yaml)"
  - "Registry dataset coinbase-exchange, series BTC-USD (daily candles, for the comparison with Bitcoin)"
  - "Registry dataset yahoo-finance, series SPY (daily bars, for the comparison with US stocks)"
  - "Registry dataset fred, series VIXCLS (daily closes of the VIX)"
  - "Registry dataset macro-calendar, series fomc.statement (the dates of the Fed's decisions; registry/datasets/macro-calendar.yaml)"
  - "Registry dataset gdelt (no LINK-USD series; registry/datasets/gdelt.yaml)"
  - "Polymarket's developer documentation, as reviewed in docs/literature/prediction-market-data.md (read on 2026-11-29)"
  - registry/tickers/LINK-USD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - scripts/ticker_profile.py
  - scripts/ticker_news.py
---

## 1. What it is

`LINK-USD` is the price of Chainlink, a crypto coin, in US dollars on Coinbase Exchange (`registry/tickers/LINK-USD.yaml`). The registry marks the venue as regulated, and `registry/datasets/coinbase-exchange.yaml` says what that means. Coinbase holds New York's BitLicense and US state money-transmitter licences. It is registered with the UK's FCA for anti-money-laundering, and it has a MiCA licence in the EU. It is not a securities or futures exchange. The prices are Coinbase's own trades, not an average over other exchanges.

**One use that the repo records.** Polymarket's documentation names Chainlink as the source that resolves its up-or-down markets ([prediction-market-data](../literature/prediction-market-data.md)). The repo holds nothing on what that use pays, or on whether any of it reaches the coin's holders.

This report gives no other facts about the Chainlink network: its supply, its fees, its staking or its large holders. It comes from an unattended run, which can use only the repo's files and registered datasets, and none of them describe these. A renewal in an interactive run should add them, with their sources.

**Hours and liquidity.** The coin trades all day, every day, so its daily bars have seven days a week. The median day of the last 365 traded about $11.5 million on Coinbase. The median day of 2021 traded $77.1 million, and that of 2025 traded $31.0 million. So the volume has fallen, but a small account's order is still a tiny share of a day.

**Costs.** The fee model is `coinbase-advanced-us` (`open_familyoffice/costs/costs.py`). At the Intro tier, under $10,000 of volume in 30 days, a maker pays 0.50% and a taker 0.90% on each side. A round trip as a taker costs 1.80% in fees before the spread. The registry has no quoted spread for this coin, so the harness estimates one from each bar's range.

**Tax (`open_familyoffice/costs/tax.py`).** The coin pays no income in our data, so every return is a capital gain or loss. The UK matches buys on the same day first, then buys in the next 30 days, then the average cost of the Section 104 pool. The US, Australia and New Zealand match first in, first out. The US model has a lower rate after one year and applies the 30-day wash-sale rule. Australia gives a 50% discount after at least 12 months. The UAE model charges no personal tax.

## 2. Who runs it

A coin has no chief executive, chief financial officer or chair, no fund manager and no index provider. `LINK-USD` has no Form 4 filings in `sec-insiders`.

Coinbase runs the venue. It decides whether the pair is listed, suspended or stopped (`registry/datasets/coinbase-exchange.yaml`). The repo holds no source on the people or companies that develop Chainlink, so this report names none.

## 3. The data

**Source.** One registered dataset: `coinbase-exchange`, symbol `LINK-USD`. The numbers block covers 2,737 daily bars from 2019-06-27 to 2026-12-23. No two bars are more than one day apart, and no day has zero volume.

**Known faults.**

- **Survivorship:** the series starts with Coinbase's first bar, not the coin's first trade. Coinbase serves the candles of the coins that it has stopped, so the dataset keeps its dead coins. But its universe is only the coins that Coinbase chose to list.
- **One venue:** Coinbase's trades avoid the fake volume that is common on unregulated exchanges ([crypto-wash-trading](../literature/crypto-wash-trading.md)). They leave out the coin's trading on every other venue, so the volume here is not its whole volume.
- **Bad prints:** the pull drops a candle whose close is more than twice, or less than half, both neighbours' closes (#1698). It does so only when those two agree within 10%. The largest daily moves in section 4 came on heavy volume.
- **Timestamps:** a daily bar runs from 00:00 to 00:00 UTC. A US stock's bar ends at 16:00 in New York. So a correlation with `SPY` compares days that end a few hours apart.

**What our copy cannot show.** The coin's supply and its unlocks, the network's fee revenue, staking, large holders' transfers, derivatives positions, and quoted spreads. A strategy that needs one of these should list it under `wanted` in its spec. For spreads, #2648 plans hourly snapshots of Coinbase's order book.

## 4. How it behaves

**Return and risk.** The annual return is 17.39%, with an annual volatility of 102.59%. The Sharpe ratio over `DTB3` is 0.64 ± 0.37, so the error is more than half of the estimate. The coin closed at $2.32 on 2019-06-27 and at $7.71 on 2026-12-23.

**Largest loss.** The coin fell 90.19% from its peak close of $52.34 on 2021-05-09 to $5.13 on 2023-06-19. It has not recovered. Its highest close since then was $29.25 on 2024-12-15, and it has fallen 73.6% from there.

**By year.** Returns from the store. 2019 starts on 2019-06-27, and 2026 ends on 2026-12-23.

| Year | `LINK-USD` | `BTC-USD` | Median daily volume |
| --- | ---: | ---: | ---: |
| 2019 | −24.0% | −35.8% | $4.3 million |
| 2020 | +538.3% | +304.6% | $20.0 million |
| 2021 | +73.3% | +59.4% | $77.1 million |
| 2022 | −71.5% | −64.2% | $21.8 million |
| 2023 | +168.2% | +155.8% | $11.3 million |
| 2024 | +33.7% | +120.8% | $20.1 million |
| 2025 | −39.0% | −6.3% | $31.0 million |
| 2026 | −36.7% | −46.3% | $11.5 million |

**Against Bitcoin.** The correlation with `BTC-USD` is 0.651 on 2,736 days, and the beta is 1.09 ± 0.04. One LINK bought 0.000208 BTC on 2019-06-27. That rose to 0.001621 BTC on 2020-08-15, nine months before the peak in dollars. It fell to a low of 0.000115 BTC on 2025-06-22, and was 0.000164 BTC on 2026-12-23. So the coin's gain against Bitcoin came in its first 14 months in our data, and it has since lost all of it.

**Shape of returns.** Skew is 0.24 and kurtosis is 9.06, against 3 for a normal distribution. The Hill tail exponents are 2.85 ± 0.24 for losses and 2.79 ± 0.24 for gains, so the two tails are about equally heavy.

**Autocorrelation.** The raw autocorrelation is −0.059 at lag 1 and −0.051 at lag 5, against a Bartlett standard error of 0.019. That error assumes independent returns with a constant variance, which this coin doesn't have, so it is too small. The autocorrelation of absolute returns is 0.195 at lag 1 and 0.086 at lag 21, so calm and wild spells last for weeks.

**Calendar.** Wednesday has the highest mean day (0.613%, SE 0.305%) and Thursday the lowest (−0.232%, SE 0.295%). January has the highest mean month (0.755% a day, SE 0.370%) and December the lowest (−0.367%, SE 0.344%). With seven days and twelve months compared, a mean of two standard errors is what chance gives somewhere.

**Market conditions.** In the numbers block's conditions from `VIXCLS` and `T10Y2Y`, condition 2 holds 76.5% of days, with a mean of 0.178% (SE 0.102%). Condition 1 holds 19.6%, with a mean of 0.506% (SE 0.304%). Conditions 3 and 4 have means of −1.180% and −1.224%. They hold only 42 and 64 days, and their standard errors are 0.940% and 1.127%.

**Against other assets.** On 1,883 common days, the correlation is 0.324 with `SPY` (beta 1.49 ± 0.15), 0.096 with `AGG` and 0.102 with `GLD`.

**Dependency graph.** The latest build has no usable edge for `LINK-USD`.

**The largest moves.**

- **March 2020:** −44.1% on 2020-03-12, the worst day. `BTC-USD` fell 38.8% and `SPY` 9.6%, and the VIX closed at 75.47. The fall was in every risky market.
- **Summer 2020:** gains of 25.4% on 2020-08-08 and 27.2% on 2020-08-12, while `BTC-USD` rose less than 2% on each day. This was the coin's own rise, and it ended in the peak against Bitcoin.
- **May 2021:** −38.2% on 2021-05-19 and +33.0% on 2021-05-24, ten and fifteen days after the peak in dollars. `BTC-USD` moved −14.3% and +11.9%.
- **2022:** −18.9% on 2022-05-09, −19.2% on 2022-05-11 and −19.4% on 2022-11-09, in market-wide falls. The write-up of `crypto-real-yield-shock` links these months to the failures of Terra and FTX.
- **December 2024:** +33.2% on 2024-12-02 and +20.9% on 2024-12-12, while `BTC-USD` fell more than 1% on each day. Our data don't say what news came with them.
- **October 2025:** −21.1% on 2025-10-10, against −7.2% for `BTC-USD`, four days after Bitcoin's peak close.

## 5. What drives it

Our data say how the coin moved, not why. The registry has no series on the network's use or the coin's supply. So this section gives the drivers that the project's reviews find for coins in general.

- **The crypto market.** A correlation of 0.651 with `BTC-USD` means that Bitcoin explains about 42% of the variance of the coin's daily returns. The rest is the coin's own or other coins'. Liu, Tsyvinski and Wu find that the market, size and three-week momentum explain the returns of the crypto strategies they test. Momentum is significant only among the larger coins ([crypto-risk-factors](../literature/crypto-risk-factors.md)).
- **Volatility after gains.** Baur and Dimpfl report that gains raise volatility by more than losses do in most large coins, but few of their estimates are significant ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)). This report doesn't test it on LINK-USD.
- **Calm coins.** Kaya and Mostowfi find positive returns for equal-weighted portfolios of the calmest liquid coins ([kaya-mostowfi-low-volatility-crypto](../literature/kaya-mostowfi-low-volatility-crypto.md)). The beta and the correlation put LINK-USD's volatility at about 1.7 times Bitcoin's. `crypto-low-volatility-monthly` picked it in only 7 months ([the paper](../../papers/crypto-low-volatility-monthly/README.md)).
- **Dead coins.** Ammann and others find that a third of the coins traded from 2014 to 2021 were delisted, most at a total loss ([crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)).
- **Risk appetite.** The beta of 1.49 to `SPY` says that the coin tends to fall with stocks. The review of Iyer (2022) on spillovers between crypto and stocks is still open (#1593).

This section cites no source without a review or an open issue, so the report opens no literature issue. A renewal in an interactive run should look for a source on how the use of an oracle network reaches the price of its coin.

## 6. What the project knows

No strategy holds `LINK-USD` alone. These strategies hold it as one of the 14 coins of the `crypto-coinbase` basket, or of a list of altcoins. The Sharpe ratios are each strategy's own, net of costs, and its 1/N benchmark's, from `backtests/<id>.json`.

| Strategy | Verdict | Span | Sharpe, net | Sharpe, 1/N |
| --- | --- | --- | ---: | ---: |
| `crypto-low-volatility-monthly` | candidate | 2016 to 2026 | +1.16 | +0.62 |
| `crypto-low-volatility-liquid-monthly` | candidate | 2016 to 2026 | +1.01 | +0.63 |
| `crypto-low-skewness-quarterly` | candidate | 2016 to 2026 | +0.81 | +0.60 |
| `crypto-risk-parity-quarterly` | candidate | 2016 to 2026 | +0.73 | +0.60 |
| `crypto-52-week-high-monthly` | candidate | 2016 to 2026 | +0.67 | +0.60 |
| `crypto-reversal-quarterly` | candidate | 2016 to 2026 | +0.64 | +0.60 |
| `crypto-beat-bitcoin-quarterly` | candidate | 2016 to 2026 | +0.64 | +0.60 |
| `crypto-dying-coin-floor-quarterly` | candidate | 2016 to 2026 | +0.63 | +0.60 |
| `crypto-low-volatility-12m` | rejected | 2017 to 2026 | +0.73 | +0.60 |
| `crypto-frog-in-the-pan-quarterly` | rejected | 2016 to 2026 | +0.47 | +0.60 |
| `crypto-altcoins-btc-year-trend-weekly` | rejected | 2017 to 2026 | +0.45 | +0.24 |
| `crypto-max-momentum-monthly` | rejected | 2015 to 2026 | +0.45 | +0.66 |
| `crypto-absolute-momentum-quarterly` | rejected | 2016 to 2026 | +0.40 | +0.60 |
| `crypto-same-month-net-of-year` | rejected | 2016 to 2026 | +0.35 | +0.60 |
| `crypto-fomo-week-skip` | rejected | 2017 to 2026 | +0.29 | +0.20 |
| `crypto-same-month-seasonal` | rejected | 2016 to 2026 | +0.27 | +0.60 |
| `crypto-btc-ratio-reversion-band-daily` | rejected | 2016 to 2026 | +0.15 | +0.59 |
| `crypto-low-volatility-12m-stop` | rejected | 2017 to 2026 | +0.13 | +0.60 |
| `crypto-momentum-cross-section-3w` | rejected | 2015 to 2026 | +0.01 | +0.66 |
| `crypto-altcoins-btc-calm-weekly` | rejected | 2017 to 2026 | −0.21 | +0.20 |
| `crypto-btc-leads-laggards-weekly` | rejected | 2016 to 2026 | −0.52 | +0.56 |

The timing rules on this universe were rejected: following Bitcoin's lead, three-week momentum, and holding altcoins only while Bitcoin is calm. The candidates mostly choose or weight coins by a slow measure, such as volatility or skewness. All of them hold many coins, so none is evidence about LINK-USD itself.

**How often the rules picked it.** `crypto-low-skewness-quarterly` held it in 8 quarters ([the paper](../../papers/crypto-low-skewness-quarterly/README.md)), and `crypto-low-volatility-monthly` in 7 months. In `crypto-low-volatility-liquid-monthly`, it is one of the coins that took the places of those that the volume floor dropped.

**Portfolios.** Three candidate portfolios hold it through their member strategies: `crypto-weekly-founders-hrp` (net Sharpe +0.81), `crypto-monthly-founders-invvol` (+0.81) and `crypto-monthly-paper-trades-hrp` (+0.70).

**A study of overnight moves.** The [Filecoin paper](../../papers/filecoin-overnight/README.md) tests whether a coin's overnight move predicts the next US stock session, for more than a hundred coins. For LINK-USD the t-statistic is −0.72, so it shows no link.

**Earlier draws.** This is the first research report on LINK-USD. Six explore draws listed it among their suggested tickers. Each built a unit on a wider universe or on other coins:

- `draw-1211125732` (#2690) built `crypto-beat-bitcoin-quarterly`, a candidate.
- `draw-1211165453` (#2713) built `crypto-low-skewness-quarterly`, a candidate.
- `draw-1214101714` (#3056) built `crypto-small-caps-lead`, a candidate that holds bitcoin and ether.
- `draw-1219060913` (#3602) built `crypto-xtz-beats-bitcoin-hourly`, which was rejected. It held Tezos only while it led Bitcoin over three weeks.
- `draw-1220114627` (#3748) built `crypto-low-volatility-liquid-monthly`, a candidate with a lower Sharpe ratio than its parent.
- `draw-1223123155` (#3945) built `crypto-holders-gain-hourly`, a candidate that holds bitcoin and ether.

## 7. This quarter

### The quarter's news

This report gives no dated news about Chainlink. An unattended run can't read external pages. `gdelt` has no LINK-USD series, so its mentions and emotions are not applicable (`scripts/ticker_news.py LINK-USD`: "`gdelt` has no mention of this ticker").

**The quarter's path.** LINK-USD closed at $14.36 on 2026-09-30, $11.63 on 2026-10-31 and $9.20 on 2026-11-30. Its lowest close of the quarter was $6.89 on 2026-12-14, and it closed at $7.71 on 2026-12-23. That is a fall of 46.3% in the quarter to date. `BTC-USD` fell 43.7% and `SPY` 3.7% over the same dates, so most of the fall came with the crypto market.

**The days that stand out.** The largest move was −11.9% on 2026-12-04, when `BTC-USD` fell more, by 13.9%. The next was −10.3% on 2026-10-29, against −4.3% for `BTC-USD`, the day after the Fed's decision of 2026-10-28. Our data don't show what caused either. The Fed's other decision of the quarter was on 2026-12-09.

### Ahead

- **Fed decisions:** 2027-01-27 at 14:00 and 2027-03-17 at 14:00, New York time (`macro-calendar`). The March meeting brings new projections. The coin trades through both.
- **Coin events:** the repo has no calendar of Chainlink's supply releases or network upgrades.
- **Delisting risk:** on 2026-11-30, Coinbase listed 847 products and had stopped 348 of them. Of 502 coins, 98 had no live product left (`registry/datasets/coinbase-exchange.yaml`). Nothing in our data points to LINK-USD as the next, and its volume is well above that of [ALGO-USD](ALGO-USD.md) and [XTZ-USD](XTZ-USD.md). If Coinbase stopped the pair, the store would mark its last bar `Delisted` (#935).

## 8. Ideas

Every pattern in this report comes from the full history to 2026-12-23. A strategy built on one of these ideas counts as a trial in its family. Only the days after that date are out of sample.

- **Scale the coin by its own recent volatility.** Hold LINK-USD at a weight that targets a fixed annual volatility, capped at one, with the rest in bills. Source: the autocorrelation of absolute returns in this report (0.195 at lag 1, 0.086 at lag 21), and [volatility-managed-portfolios](../literature/volatility-managed-portfolios.md). Prior evidence is mixed: `crypto-vol-managed` on bitcoin and ether is a candidate, but `crypto-vol-managed-altcoins-hourly` on two altcoins was rejected. So it counts in the `crypto-vol-managed` family. Test: against a constant mix of LINK-USD and bills with the same mean weight, after taker fees. Refuted if its Sharpe ratio after 2026-12-23 is not above the mix's. `data_through: 2026-12-23`.
- **Follow or fade a rise that is the coin's own.** Take the days on which LINK-USD beat its beta to `BTC-USD` by more than two of its recent residual standard deviations, such as 2024-12-02. Hold the coin for the next five days, else bills. Source: this report's largest moves, with [weekly-reversal-lehmann](../literature/weekly-reversal-lehmann.md) for reversal and [crypto-risk-factors](../literature/crypto-risk-factors.md) for momentum, which predict opposite signs. The thesis must choose one sign before the test. Test: on all 13 altcoins of `crypto-coinbase`, not on LINK-USD alone, after taker fees. Measure the mean return of the five days, less that of any five days. Refuted if it has the wrong sign or is smaller than the 1.80% round trip in fees. `data_through: 2026-12-23`.
- **Leave altcoins in turbulent market conditions.** Hold the coins of `crypto-coinbase` in equal shares, and hold bills when the market is in condition 3 or 4 of the `VIXCLS` and `T10Y2Y` model. Source: this report's condition table and [regime-modeling-gmm](../literature/regime-modeling-gmm.md). The two conditions hold only 106 of this coin's days, and coins fall together, so the evidence is thin. Test: against the same coins held always, after taker fees. Refuted if the drawdown is not smaller, or the Sharpe ratio is not higher, after 2026-12-23. If no such day comes, the test decides nothing. `data_through: 2026-12-23`.
