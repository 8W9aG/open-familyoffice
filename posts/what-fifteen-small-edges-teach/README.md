# Fifteen Small Edges: What Our Best Portfolio Teaches, and Why It Still Misses 2.0

Published 2026-12-31.

Our best portfolio holds fifteen strategies, and most of them are modest. The median strategy has a Sharpe ratio of 0.69 since 2018, after costs. Together they reach 1.85. That is under the 2.0 that the portfolio claimed before its test, so [its claim is refuted](../../registry/portfolios/fifteen-sources-new-listings.md). It trades nothing with real money. This post explains what the fifteen have in common, what failed around them, and what the result can't show.

All ratios here are monthly returns over Treasury bills, after costs. They come from the records in `backtests/`.

## 1. The fifteen strategies

| Strategy | What it does | Since 2018 | Since 2023 |
| --- | --- | ---: | ---: |
| [Closed-end funds](../../registry/strategies/closed-end-fund-discounts-within-type.md) | Buys funds that are cheap for themselves, shorts the dear ones | 1.27 | 0.52 |
| [Kalshi's GDP markets](../../registry/strategies/kalshi-gdp-stock-quarter.md) | Bets on growth after a large move in shares, from 2021 | 1.19 | 1.03 |
| [Crypto and the dollar](../../registry/strategies/crypto-dollar-falling.md) | Holds bitcoin and ether after the dollar falls | 1.03 | 0.50 |
| [Football, Pinnacle's price](../../registry/strategies/football-pinnacle-value-all-outcomes.md) | Bets where a bookmaker pays more than Pinnacle's fair odds | 0.94 | 0.87 |
| [Football, outlying odds](../../registry/strategies/football-odds-dispersion-22-divisions.md) | Bets where one bookmaker is far above the average | 0.86 | 0.28 |
| [New listings](../../registry/strategies/new-listings-short-drift.md) | Shorts new shares from day 100 to day 200 | 0.72 | 0.25 |
| [Rights offers, funds](../../registry/strategies/rights-offering-funds-short.md) | Shorts a fund while it sells new shares to its holders | 0.69 | 0.83 |
| [Catastrophe bonds](../../registry/strategies/catastrophe-bond-funds.md) | Earns a premium to insure storms and earthquakes | 0.69 | 2.96 |
| [Gold](../../registry/strategies/gold-real-yield-shock-exit.md) | Holds gold, except after a jump in real yields | 0.65 | 0.79 |
| [Before the Fed](../../registry/strategies/pre-fomc-drift-hourly.md) | Holds US shares in the day before a Fed statement | 0.61 | 0.14 |
| [Convertible arbitrage](../../registry/strategies/convertible-arbitrage-funds.md) | Holds two funds that buy from those who must sell | 0.61 | 0.83 |
| [Profitable companies](../../registry/strategies/gross-profitability-sp100.md) | Holds the ten most profitable of the S&P 100 | 0.57 | 0.50 |
| [Rights offers, companies](../../registry/strategies/rights-offering-companies-short.md) | Shorts a company while it sells new shares to its holders | 0.43 | -0.11 |
| [Futures](../../registry/strategies/futures-risk-parity-commodities-vol-target.md) | Spreads its risk over shares, bonds and metals | 0.38 | 0.65 |
| [Bank lending](../../registry/strategies/vwehx-lending-standards.md) | Holds high-yield bonds while banks ease their standards | 0.12 | -0.49 |

Three of them carry the verdict *rejected* on their own: the two football rules and the rights offers of companies.

## 2. Lesson one: difference matters more than strength

No strategy in the table comes near 1.85 alone. The portfolio gets there because its members seldom move together. The mean correlation between two members is 0.07.

The exceptions show the cost of overlap. Profitable companies, convertible arbitrage and futures all rise and fall with the stock market. Their correlations reach 0.76, so they count as little more than one bet. The portfolio gives profitable companies, futures and gold two-thirds of the usual risk for that reason.

A new strategy helps when its Sharpe ratio is higher than its correlation with the portfolio times the portfolio's ratio. So a strategy at 0.6 that moves on its own adds more than one at 1.0 that copies what we hold.

But a low correlation alone finds nothing. We chose the 100 strategies with the lowest correlation in 2018 to 2021. Their median ratio from 2022 was -0.17.

## 3. Lesson two: know who pays

The more independent members have a clear payer:

- **Someone must trade.** A fund that sells new shares pushes its own price down. Holders of convertible bonds sometimes have to sell.
- **Someone wants insurance.** Catastrophe bonds pay investors to carry a risk that insurers don't want.
- **A price is slow or wrong.** One bookmaker lags the others. Kalshi's markets lag the stock market. Private investors push closed-end funds away from the value of their assets.

Most of these markets are small. That suits a portfolio of USD 100,000, and it also limits how much money the strategies can hold.

## 4. Lesson three: costs end most ideas

The search for a ratio of 2.0 tested about 100 other ideas, and nearly all of them failed. Three kinds of failure came back again and again:

- **The gain is real but too small.** Large Australian shares gain 0.07% in the session before a Reserve Bank decision. One purchase and sale costs 0.20%.
- **The other half can't be traded.** Cheap Australian investment companies beat the dear ones by a useful margin. The whole group fell against the market, and few of its members are likely to be available to short.
- **The effect stays in its first sample.** Shares that joined China's CSI 300 fell by 3.3% in 60 sessions. The same test on US indexes found nothing.

## 5. What this can't show

- **The members were chosen on these same years.** The search counts 250 trials. The ratio to expect from here is lower than 1.85.
- **Most members have weakened.** The median ratio falls from 0.69 since 2018 to 0.52 since 2023. The portfolio's own ratio falls to 1.65.
- **2026 paid almost nothing.** The portfolio made 0.1% over bills.
- **The returns are small.** Since 2018 the portfolio earns 5.0% a year over bills, with a volatility of 2.7%. The Sharpe ratio says that the ride was smooth, not that the gain was large.
- **Some costs are estimates.** The fee to borrow a new share comes from option prices, and one day's fees in 2026 stand in for the closed-end funds.

## 6. What we do next

On paper, one more independent source with a ratio of about 0.76 would lift 1.85 to 2.0. So we look for a payer first, then check the cost of a trade, then the overlap with what we hold. Only then do we run a test, and we publish it whatever it shows.
