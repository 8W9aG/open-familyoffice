---
ticker: BTC-USD
written: 2026-12-31T22:05:00Z
quarter: 2026Q4
data_through: 2026-12-30
driver: ""
summary: >-
  Bitcoin against the US dollar on Coinbase Exchange, a regulated US venue, with daily bars from
  2015-07-20. Over eleven years it compounded at 57.28% a year with 66.55% volatility, a 0.253
  correlation to SPY, and repeated 65% to 84% drawdowns including a 40.22% fall in 2026Q4. Our data
  cover spot prices and volume on one exchange, so this report describes its moves and macro regimes
  without observing on-chain flows or ETF creations directly.
sources:
  - https://bitcoin.org/bitcoin.pdf
  - https://docs.cdp.coinbase.com/exchange/introduction/welcome
  - https://www.coinbase.com/advanced-fees
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://doi.org/10.1093/rfs/hhaa113
  - https://doi.org/10.1016/j.jfineco.2019.07.001
  - https://doi.org/10.1111/jofi.12903
  - "Registry dataset coinbase-exchange, series BTC-USD (daily candles, 2015-07-20 to 2026-12-30; registry/datasets/coinbase-exchange.yaml)"
  - "Registry dataset gdelt (no BTC-USD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/BTC-USD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - scripts/ticker_profile.py
  - scripts/ticker_news.py
---

## 1. What it is

`BTC-USD` is the spot price of Bitcoin in US dollars on Coinbase Exchange (`registry/tickers/BTC-USD.yaml`). Bitcoin is a decentralized proof-of-work ledger described by Satoshi Nakamoto in 2008. The protocol caps total issuance at 21 million coins and halves the block subsidy every 210,000 blocks. The fourth halving in April 2024 cut the block reward to 3.125 BTC per block.

Coinbase Exchange is a US-regulated spot venue (`registry/datasets/coinbase-exchange.yaml`). Coinbase holds New York's BitLicense and US state money-transmitter licences. It also holds UK FCA anti-money-laundering registration and an EU MiCA licence. It is not a securities or futures exchange, and its bars reflect Coinbase's own trades rather than a global composite.

**Hours and liquidity.** Bitcoin trades 24 hours a day, seven days a week, with daily candles closing at 00:00 UTC. In 2026 through December 30, the median daily dollar volume on Coinbase reached $556.5 million. That compares with $719.0 million in 2025, $710.6 million in 2024, and $747.7 million in 2021. Liquidity is deep enough that small-account orders face negligible market impact on Coinbase.

**Costs.** Every `BTC-USD` fill pays the `coinbase-advanced-us` fee schedule (`open_familyoffice/costs/costs.py`). At the Intro tier below $10,000 of 30-day volume, makers pay 0.50% and takers pay 0.90% per side. A taker round trip therefore costs 1.80% in fees before the bid-ask spread. Because the registry stores no quoted spread for `BTC-USD`, the backtest harness estimates spread from each bar's high-low range. High trading fees penalize weekly or daily churn severely.

**Tax (`open_familyoffice/costs/tax.py`).** Spot Bitcoin pays no interest or dividend income, so every realized return is a capital gain or loss. The UK matches same-day buys first, then buys within 30 days, then the Section 104 average-cost pool. The US, Australia, and New Zealand match first in, first out. The US applies a lower long-term rate after one year and models the 30-day wash-sale rule. Australia applies a 50% discount after 12 months, and the UAE charges no personal tax.

## 2. Who runs it

Bitcoin has no chief executive, chief financial officer, board chair, fund manager, or index provider. `BTC-USD` has no Form 4 filings in `sec-insiders`. Open-source contributors maintain the Bitcoin Core reference software, and network nodes enforce consensus rules independently.

Coinbase runs the trading venue (`registry/datasets/coinbase-exchange.yaml`). Coinbase controls listing status, fee tiers, custody, and trading halts on `BTC-USD`.

## 3. The data

**Source.** One registered dataset: `coinbase-exchange`, symbol `BTC-USD`. The numbers block covers 4,182 daily bars from 2015-07-20 to 2026-12-30, giving 4,181 daily returns. Median spacing is 1.0 day, with zero gaps exceeding seven days and a longest gap of one day. Hourly candles start on 2015-01-01.

**Known faults.**

- **Survivorship:** Bitcoin is the surviving flagship of the crypto market. Coinbase keeps delisted coins in its API, avoiding listing-delisting bias within Coinbase. However, Coinbase never listed most failed 2014–2018 coins.
- **One venue:** Single-venue Coinbase prices avoid offshore wash trading ([crypto-wash-trading](../literature/crypto-wash-trading.md)), but they omit offshore spot, perpetual futures, and US spot ETF volume.
- **Bad prints:** The pull drops candles whose close exceeds twice or falls below half of both neighbours when those neighbours agree within 10% (#1698). No daily `BTC-USD` candle fails that filter.
- **Timestamps:** Daily crypto bars close at 00:00 UTC, whereas US equity bars close at 16:00 New York time. Cross-asset correlations with `SPY`, `AGG`, and `GLD` compare non-synchronous daily windows.

**What our copy cannot show.** Our store lacks on-chain transaction flows, exchange reserves, perpetual-futures funding rates, and CME futures open interest. It also lacks daily US spot ETF creations and redemptions, stablecoin supply, and quoted order-book spreads. Strategies requiring those inputs must declare them under `wanted`. Issue #2648 tracks hourly Coinbase order-book snapshots for quoted spreads.

## 4. How it behaves

**Return and risk.** From 2015-07-20 to 2026-12-30, `BTC-USD` compounded at 57.28% a year with 66.55% annual volatility (`scripts/ticker_profile.py BTC-USD`). Its Sharpe ratio over `DTB3` is 0.98 ± 0.30. It opened our history at $280.00 on 2015-07-20, peaked at $124,720.09 on 2025-10-06, and closed at $49,949.03 on 2026-12-30.

**Largest losses.** The worst peak-to-trough drawdown reached 83.80% from 2017-12-16 to 2018-12-15, recovering in 716 days. A second severe bear market fell 64.2% in calendar year 2022. From its 2025-10-06 peak close of $124,720.09, `BTC-USD` dropped 65.51% to a 2026-12-05 trough of $43,021.46 and has not yet recovered that peak.

**By year.** Returns and median daily dollar volume from `coinbase-exchange/BTC-USD.jsonl` (2015 starts 2015-07-20, 2026 ends 2026-12-30).

| Year | `BTC-USD` | Median daily volume |
| --- | ---: | ---: |
| 2015 | +53.7% | $1.9 million |
| 2016 | +126.2% | $2.8 million |
| 2017 | +1,324.2% | $33.0 million |
| 2018 | −73.4% | $71.4 million |
| 2019 | +94.1% | $64.4 million |
| 2020 | +304.6% | $122.0 million |
| 2021 | +59.4% | $747.7 million |
| 2022 | −64.2% | $534.2 million |
| 2023 | +155.8% | $338.0 million |
| 2024 | +120.8% | $710.6 million |
| 2025 | −6.3% | $719.0 million |
| 2026 | −42.9% | $556.5 million |

**Shape of returns.** Daily skew is −0.04 and kurtosis is 11.30 against 3 for a normal distribution. Hill tail exponents are 2.80 ± 0.19 on the lower tail and 2.50 ± 0.17 on the upper tail. Both tails are heavy, with slightly heavier right-tail bursts.

**Autocorrelation.** Raw autocorrelation is −0.043 at lag 1, +0.023 at lag 5, and −0.017 at lag 21 (Bartlett IID SE 0.015). Absolute-return autocorrelation is 0.209 at lag 1, 0.173 at lag 5, and 0.139 at lag 21. Volatility therefore clusters strongly over weeks, even when daily returns show weak lag-1 mean reversion.

**Calendar.** Monday has the highest mean day (+0.398%, SE 0.156%) and Thursday the lowest (−0.054%, SE 0.173%). October has the highest mean month (+0.499% a day, SE 0.129%) and June the lowest (−0.035%, SE 0.209%). Comparing seven weekdays and twelve months produces two-SE swings by chance alone.

**Market conditions.** Across the numbers block's `VIXCLS` and `T10Y2Y` regimes, condition 1 holds 30.1% of days (1,260 days) with a +0.410% daily mean (SE 0.101%). Condition 2 holds 66.5% of days (2,780 days) with a +0.111% mean (SE 0.062%). Stress conditions 3 and 4 hold only 53 and 88 days with negative means (−0.536% and −0.259%) and wide standard errors (0.592% and 0.669%).

**Against benchmarks.** Over 2,879 common trading days, `BTC-USD` shows a 0.253 correlation with `SPY` (Newey-West beta 0.85 ± 0.10). Its correlation is 0.099 with `AGG` (beta 1.14 ± 0.47) and 0.116 with `GLD` (beta 0.42 ± 0.08). This low correlation to both equities and gold underpins cross-asset portfolio designs.

**Dependency graph.** The latest build finds no usable edge for `BTC-USD`.

**Largest single-day moves.**

- **March 2020:** −38.81% on 2020-03-12 during the global COVID-19 liquidity dash, the worst single day in our record.
- **2017 retail mania:** +27.20% on 2017-07-20, +20.24% on 2017-12-06, and +23.42% on 2017-12-07, alongside a −15.69% drop on 2017-09-14.
- **February 2021:** +19.49% on 2021-02-08 during corporate treasury adoption news.
- **June 2022:** −15.42% on 2022-06-13 during crypto lender freezes and aggressive Federal Reserve tightening.

## 5. What drives it

- **Crypto-native momentum and attention.** Liu and Tsyvinski (2021) find near-zero exposure to equity, currency, or gold factors in 2011–2018 data. They also find strong time-series momentum and investor-attention predictability ([bitcoin-risks-and-returns](../literature/bitcoin-risks-and-returns.md)). Liu, Tsyvinski, and Wu (2022) extend this to market, size, and three-week momentum factors across coins ([crypto-risk-factors](../literature/crypto-risk-factors.md)).
- **Global order flow and market segmentation.** Makarov and Schoar (2020) show that one global signed-order-flow component explains 80% to 85% of Bitcoin return variance. Cross-border capital controls also create wide exchange spreads ([crypto-trading-and-arbitrage](../literature/crypto-trading-and-arbitrage.md)).
- **Stablecoin liquidity and structural risk.** Griffin and Shams (2020) document that concentrated Tether flows coincided with roughly half of Bitcoin's 2017 rally, highlighting off-exchange liquidity risk ([bitcoin-tether-manipulation](../literature/bitcoin-tether-manipulation.md)). Wash trading on unregulated venues adds further noise ([crypto-wash-trading](../literature/crypto-wash-trading.md)).
- **Volatility clustering without strong leverage asymmetry.** Baur and Dimpfl (2018) report that Bitcoin lacks the clear equity leverage effect. Volatility scaling therefore controls risk directly ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)). Kaya and Mostowfi (2022) confirm that low-volatility crypto selection improves risk-adjusted returns ([kaya-mostowfi-low-volatility-crypto](../literature/kaya-mostowfi-low-volatility-crypto.md)).
- **Macro liquidity and real yields.** Across 2015–2026, Bitcoin rallied sharply during US dollar weakness and calm VIX regimes. It sold off heavily during the 2022 and 2026 Federal Reserve tightening cycles.

## 6. What the project knows

The registry holds 143 strategies and 15 portfolios that trade or read `BTC-USD`. Of the 143 strategies, 48 hold `candidate` or `reference` verdicts and 95 hold `rejected` verdicts. High-frequency hourly, intraday, and weekly-churn rules fail net of `coinbase-advanced-us` fees, whereas slow macro filters, volatility targeting, and cross-asset pairings survive.

Selected registered `BTC-USD` strategies from `backtests/` and `registry/strategies/`:

| Strategy | Verdict | Span | Net Sharpe | Max drawdown |
| --- | --- | --- | ---: | ---: |
| `passive-btc` | reference | 2015 to 2026 | +1.01 | −84% |
| `crypto-dollar-falling` | candidate | 2015 to 2026 | +1.51 | −68% |
| `btc-halving-cycle` | candidate | 2015 to 2026 | +1.21 | −59% |
| `crypto-vix-calm` | candidate | 2015 to 2026 | +1.18 | −53% |
| `crypto-vol-managed-variance-30d` | candidate | 2015 to 2026 | +1.15 | −64% |
| `crypto-low-volatility-monthly` | candidate | 2016 to 2026 | +1.15 | −91% |
| `aaau-btc-hard-asset-barbell` | candidate | 2016 to 2026 | +1.11 | −19.3% |
| `bitcoin-attention` | candidate | 2016 to 2026 | +0.97 | −65% |
| `abt-gld-btc-triad` | candidate | 1981 to 2026 | +0.65 | −22.0% |
| `btc-expiry-week` | rejected | 2020 to 2026 | +0.11 | −89% |
| `btc-monday` | rejected | 2015 to 2026 | −3.20 | −100.0% |

No earlier `registry/draws/` entry targeted `BTC-USD` specifically as a standalone research draw.

## 7. This quarter

### The quarter's news

`BTC-USD` fell 40.22% in 2026Q4, dropping from $83,556.14 on 2026-09-30 to $49,949.03 on 2026-12-30. It touched a quarter high close of $86,507.11 on 2026-10-04 before sliding to a trough close of $43,021.46 on 2026-12-05. Hawkish Federal Reserve policy, 10-year Treasury yields above 5%, and heavy US spot Bitcoin ETF redemptions weighed on the asset throughout the quarter.

- **2026-10-28 (FOMC hold at 3.75%–4.00%).** The Federal Reserve released its policy statement during US afternoon hours on 2026-10-28, holding rates steady. The 2026-10-28 UTC session absorbed the news.
- **2026-12-05 (Capitulation trough).** Bitcoin fell to a 2026 trough close of $43,021.46 on Saturday, 2026-12-05, amid spot ETF outflows and a brief cryptography panic narrative. US equity markets had no session that day.
- **2026-12-09 (FOMC 25 bps hike to 4.00%–4.25%).** The FOMC voted 12–0 on 2026-12-09 to raise the federal funds rate by 25 basis points to 4.00%–4.25%, citing persistent inflation. The 2026-12-09 UTC session absorbed the release and staged a sharp relief rally from oversold levels.

Session returns from `scripts/ticker_news.py BTC-USD`:

| Session | Return | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-28 | +0.56% | +0.21% |
| 2026-12-05 | −5.30% | no bar |
| 2026-12-09 | +6.67% | +6.62% |

**GDELT sentiment.** Not applicable. `gdelt` has no series for `BTC-USD` (`registry/datasets/gdelt.yaml`).

### Ahead

- **Q1 2027 FOMC meetings.** The Federal Reserve's scheduled Q1 2027 policy meetings in late January and mid-March remain the primary macro catalysts while real yields sit near cycle highs.
- **Spot ETF flow stabilization.** After net 2026 US spot Bitcoin ETF outflows, Q1 2027 institutional rebalancing will test whether redemption pressure persists.
- **Supply schedule.** Bitcoin's block reward remains fixed at 3.125 BTC per block until the fifth halving projected for 2028.

## 8. Ideas

> **Hindsight.** All patterns above describe 2015-07-20 through 2026-12-30 and are in-sample. No idea below claims a verified edge until tested out of sample after `data_through`.

- **Inverse-volatility hard-asset barbell (`BTC-USD`, `GLD`, `VGSH`).** Combine `BTC-USD` with `GLD` (0.116 correlation) and short Treasuries `VGSH` using trailing 63-day inverse volatility, rebalancing monthly. Source: Liu and Tsyvinski (2021) on Bitcoin's low correlation to traditional assets ([bitcoin-risks-and-returns](../literature/bitcoin-risks-and-returns.md)). Refuted if net Sharpe fails to beat equal-weight and `SPY` or equity beta exceeds 0.25 after `data_through: 2026-12-30`.
- **Dollar-trend plus gold/Treasury defense (`BTC-USD`, `GLD`, `VGIT`, `VGSH`).** Hold inverse-volatility `BTC-USD` and `GLD` only when the trade-weighted US dollar (`DTWEXBGS`) trends lower, rotating into `GLD` and `VGSH` when the dollar strengthens. Source: `crypto-dollar-falling` and macro liquidity regimes in section 4. Refuted if net Sharpe fails to exceed passive `BTC-USD` with lower drawdown after `data_through: 2026-12-30`.
- **Real-yield and VIX double-gated Bitcoin-gold sleeve.** Allocate to `BTC-USD` only when `VIXCLS` is calm and real yields (`DFII10`) are falling, parking the reserve leg in `GLD` and `VGSH`. Source: Baur and Dimpfl (2018) and section 4 market conditions. Refuted if post-source OOS Sharpe trails passive `BTC-USD` and `GLD` after `data_through: 2026-12-30`.
- **Volatility-managed Bitcoin plus intermediate Treasury risk parity (`BTC-USD`, `VGIT`).** Pair volatility-targeted `BTC-USD` with `VGIT` so that neither leg dominates portfolio variance, exploiting the 0.099 bond correlation. Source: Moreira and Muir (2017) and [bitcoin-risks-and-returns](../literature/bitcoin-risks-and-returns.md). Refuted if net Sharpe falls below 1/N or max drawdown exceeds 25% after `data_through: 2026-12-30`.
- **Multi-horizon trend-filtered Bitcoin-gold-cash triad.** Scale `BTC-USD` exposure by the agreement of 63-day, 126-day, and 252-day trend signals, shifting unallocated capital into `GLD` and `VGSH`. Source: Liu and Tsyvinski (2021) time-series momentum adapted for high Coinbase fees. Refuted if net Sharpe after `coinbase-advanced-us` fees fails to beat passive `BTC-USD` after `data_through: 2026-12-30`.
