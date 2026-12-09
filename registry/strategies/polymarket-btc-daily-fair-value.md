# Buy the side of Polymarket's daily Bitcoin markets that Bitcoin's own price says is too cheap

Draw `draw-1209030206`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test.

## The claim

Polymarket's daily Bitcoin up-or-down markets don't always price what Bitcoin has already done since the day's start. Each hour, Bitcoin's move since the last noon in New York, its recent volatility and the hours left give a chance of Up. When a side's last price is 5c or more below its chance, buying that side as a taker and holding it to resolution earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market is a binary option on Bitcoin. It pays 1 when Bitcoin's price at noon New York time is above its price at noon the day before. So its value follows from Bitcoin's price now, its volatility and the time left. Portnaya (2026) compares three Polymarket Bitcoin threshold markets with the value that Binance's options imply. The Polymarket price was 5.6 cents above the value in the main market and 6.3 cents in all three. The gap closed slowly, with a half-life of 4.2 hours. A gap that lasts for hours can be traded at an hourly decision.

The gap can last because the traders who hold these contracts are not the ones who price options, and because the money in a contract is locked until it resolves. The losers are the traders who bet on a direction with no model of the chance, and the makers whose quotes are old when Bitcoin moves.

It may fail for four reasons, known before this test:

- The source's contracts are from 2023 and have a fixed threshold and a life of weeks. These markets last one day and started in 2025. Automated traders may keep them in line with Bitcoin within seconds.
- The source's gain after costs is weak: 16 trades, with a 95% interval that includes zero. Its trades are hedged, and this rule's are not.
- The last trade may be up to an hour old. A gap may be an old print that nobody can trade at. The replay fills only at later trades, so such a gap earns nothing.
- The volatility is the last week's, not the options'. Bitcoin's volatility differs by hour and by weekday, so the chance has an error of its own.

## The sources

- Portnaya, V. (2026), "Do Prediction Markets Match Option Prices? Bitcoin Threshold Evidence from Binance and Polymarket", arXiv 2606.19517, submitted on 17 June 2026. This is the main source. It names the months of its contracts (August and September 2023 for Bitcoin) and gives no last day of its data. So the spec's `source` has only `published: 2026-06-17`. This run read it through a `web-fetch` subagent.

The source's own gain is not evidence here. This rule is also not the source's: it has no options, no hedge and no early exit.

## The exact rule

- **Markets:** each market of Polymarket's daily Bitcoin up-or-down series (`POLYMARKET-BTC-DAILY`). Yes is "Up". The end is noon New York time on the UTC date of the market's recorded close. The start is noon New York time on the day before. A market whose recorded close is before 12:00 UTC is skipped, because its date is not clear. (82 early markets record 12:00 UTC, and the replay stops trading them then.)
- **Signal:** Coinbase's hourly closes of `BTC-USD`, each known at the end of its hour. The markets resolve on Binance's BTC/USDT. The rule uses the ratio of two Coinbase prices, so a constant difference between the two venues cancels.
- **When:** each hour on the hour, from 1 hour after the start to 1 hour before the end.
- **Chance:** S is the close of the hour that ends at the decision. S0 is the close of the hour that ends at the start. v is the root mean square of the last `lookback` = 168 hourly log returns. h is the hours from the decision to the end. The chance of Up is Φ(ln(S / S0) / (v √h)), where Φ is the normal distribution function. There is no drift and no interest. When S, S0 or any of the 169 hourly closes is missing, the rule buys nothing.
- **Price:** the last traded Up price, from a trade in the last hour (`fresh` = 1). With no such trade, the rule buys nothing. The price of Down is 1 less it.
- **Gap:** buy the side whose chance less its price is at least `gap` = 0.05, when its price is from `low` = 0.10 to `high` = 0.90. The source's mean friction is 4.3 cents, so 5 cents is above it. Outside the band, the normal distribution is least reliable.
- **Size:** `stake` = 5% of the bankroll for each market, and at most one purchase in a market.
- **Fill:** as a taker, at the prices of trades in the next hour in which a taker bought the same side, with Polymarket's taker fee (`polymarket-economics`). The position is held to resolution.
- **Benchmark:** cash.

No other value of these parameters will be tried.

## The result expected, and what refutes it

Expected: a purchase on more than a third of the days, a positive mean return on each dollar staked after fees, and a return a year above bills'.

Refuted: a mean return on each position at or below zero, a return a year at or below bills', or a rejection by the harness. That would say that the gaps at an hourly decision are old prints or errors of the model, and not money left by other traders.
