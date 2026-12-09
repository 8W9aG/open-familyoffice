# Buy the cheap side of Polymarket's daily Bitcoin markets, with a volatility for each hour of the day

Draw `draw-1209203541`: a revise draw for an hourly strategy in the prediction markets market, of `polymarket-btc-daily-fair-value`. This thesis was written before any test. It is a new trial in the family `polymarket-btc-daily-fair-value`.

## The claim

The first unit's chance of Up was worse than the market's last price: its Brier score was 0.182 against the price's 0.178. Its write-up names the cause that it suspected first: its volatility was the last week's, the same for a quiet night as for the hours of the US day. If the chance uses a volatility for each hour of the day that is left, it is more accurate. Then a side that last traded 5c or more below that chance, bought as a taker and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

The mechanism is the first unit's. Each market is a binary option on Bitcoin's price at noon New York time against its price at noon the day before. Its value follows from Bitcoin's move so far, its volatility and the time left. Portnaya (2026) finds Polymarket's Bitcoin prices some cents from the value that options imply, with a half-life of hours. The losers are directional traders with no model and makers with old quotes.

What changes is the volatility. Bitcoin's hourly returns are larger in the hours when Europe and the US trade, and in the hour of US releases, than in the Asian night. A flat volatility gives too wide a distribution at 3 a.m. with 9 quiet hours left, and too narrow a one at 8 a.m. with the US open still to come. The first unit bought most where it was most wrong, from 6 to 12 hours before the end (-29.3% on 78 positions). Those decisions are in the New York night, where a flat volatility is most wrong about the hours left. A volatility for each hour of the day fixes that error, and it doesn't need data that this repo doesn't have.

It may fail for these reasons, known before this test:

- The first unit's other errors stay: the last trade can be an hour old, the fill costs about 2c more than the last trade, and Coinbase's price is not Binance's.
- The market's price may already know the hour of the day. Then the better chance is closer to the price, the rule buys less often, and what it buys has a smaller gap.
- 28 days give 28 returns for each hour, so each hour's variance has its own error.

## The sources

- Portnaya, V. (2026), "Do Prediction Markets Match Option Prices? Bitcoin Threshold Evidence from Binance and Polymarket", arXiv 2606.19517, submitted on 17 June 2026. This is the main source, as for the first unit. It gives no last day of its data, so the spec's `source` has only `published: 2026-06-17`. This unattended run read no source again: it rests on the first unit's write-up of it. Its literature issue is #2331.
- `polymarket-btc-daily-fair-value`'s write-up: what failed there.

No page in `docs/literature/` covers Bitcoin's volatility by the hour of the day. This run searched no web, as an unattended run must not.

## The exact rule

All as in `polymarket-btc-daily-fair-value`, except the volatility:

- **Markets:** each market of `POLYMARKET-BTC-DAILY`. Yes is "Up". The end is noon New York time on the UTC date of the recorded close, and the start is noon New York time on the day before. A market with a recorded close before 12:00 UTC is skipped.
- **Signal:** Coinbase's hourly closes of `BTC-USD`, each known at the end of its hour.
- **When:** each hour on the hour, from 1 hour after the start to 1 hour before the end.
- **Volatility:** take the last `days` × 24 hourly log returns, with `days` = 28. Each return belongs to the hour of the day, in UTC, at which its bar starts. The variance of an hour of the day is the mean of its 28 squared returns. The variance to the end is the sum of the variances of the hours of the day from the decision to the end: one term for each hour left.
- **Chance:** S is the close of the hour that ends at the decision and S0 that of the hour that ends at the start. The chance of Up is Φ(ln(S / S0) / √(variance to the end)), with no drift and no interest. When S, S0 or any of the `days` × 24 + 1 hourly closes is missing, or when the variance to the end is zero, the rule buys nothing.
- **Price:** the last traded Up price, from a trade in the last hour (`fresh` = 1). The price of Down is 1 less it.
- **Gap:** buy the side whose chance less its price is at least `gap` = 0.05, when its price is from `low` = 0.10 to `high` = 0.90.
- **Size:** `stake` = 5% of the bankroll for each market, and at most one purchase in a market.
- **Fill:** as a taker, at the prices of the next hour's trades in which a taker bought the same side, with Polymarket's taker fee. Held to resolution.
- **Benchmark:** cash.

The gap, the band, the stake and the freshness are the first unit's, so the test changes only the volatility. No other value of `days` or of the other parameters will be tried.

## The result expected, and what refutes it

Expected: a Brier score for the chance below the last price's 0.178 on the hours with a fresh trade, a positive mean return on each position after fees, and a return a year above bills'.

Refuted: a mean return on each position at or below zero, a return a year at or below bills', or a rejection by the harness. That would say that a flat volatility was not what made the first unit's gaps errors of the model, or that the market already knows Bitcoin's hour of the day.
