# Buy the side of Polymarket's daily Bitcoin markets that Bitcoin's own price says is too cheap

Draw `draw-1209030206`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test.

## In brief

- **Claim:** Polymarket's daily Bitcoin up-or-down markets don't fully price Bitcoin's move since the last noon, so a side below its model chance is too cheap.
- **Rule:** Each hour, buy a side that last traded 5c or more below the chance from Bitcoin's move, volatility and time left, at 10c to 90c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -1.33 and -62.0% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 82.7%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-fair-value` replayed the rule on the series' markets from 16 March 2025 to 5 December 2026 (630 days), with the parameters above and with no others. The rule is `open_familyoffice/strategies/polymarket/polymarket_btc_daily_fair_value.py`, with its tests in `tests/test_polymarket_btc_daily_fair_value.py`. The contract replay gave only daily signals before, so #2330 first gave an hourly strategy its signals' hourly bars. The backtest ran again after a change to the code's form, with the same rule, and gave the same numbers.

## The result

**Rejected.** The bankroll lost 62.0% a year (81.1% in all), against bills' 4.0% a year (7.0% in all). Its Sharpe ratio is -1.33, its drawdown 82.7%, and its deflated Sharpe ratio 0.05, under the level of 0.95. StepM doesn't reject a zero alpha. Fees were 3.1% of the starting capital, so they don't explain the loss.

**After the source.** The edge didn't hold after the source's publication on 17 June 2026, and it wasn't there before it. The Sharpe ratio is -1.32 over the 459 days before and -1.12 over the 171 days after. The mean excess over bills is -0.233% and -0.198% a day.

**The thesis didn't hold.** The rule bought on most days, as expected: 521 of 3,279 hourly orders filled, each in a different market. But the mean position lost money, which is the refutation that the thesis gave.

Such a large loss can be an error in the rule, so this run checked it. The check is a separate script that reads the same trades and is not a trial. It fills each first order with a fixed budget of 5,000, so its returns are not the replay's.

- **The window is right.** The direction of Coinbase's price from noon to noon agrees with 611 of 626 payouts. In the other 15, Bitcoin moved by 0.18% or less, so the difference between Coinbase and Binance, or of a minute, can decide them.
- **The chance is not wrong on average, but the price is better.** Over all the hours with a fresh trade, the Brier score is 0.182 for the rule's chance and 0.178 for the last price. A lower score is better. So the market already knows what Bitcoin's move says, and more.
- **The rule picks the hours in which the model is wrong.** On the 521 purchases, the mean chance was 58.3%, the last price 51.5c and the price paid 53.7c with fees. The side won 50.7% of the time. That is close to the last price and 7.6 points below the chance, with a standard error of about 2.2 points. A gap between the two is mostly the model's error.
- **The fill costs about 2c.** The next hour's takers paid more than the last trade. That alone takes about a third of the mean gap of 6.8c.

The mean position lost 6.9% of its cost. The loss was largest from 6 to 12 hours before the end (-29.3% on 78 positions) and near zero more than 12 hours before it. The 32 purchases with a gap of 10c to 20c gained 13.3%. These splits were seen after the test, on few positions, and they are not evidence for another rule. A rule built on one is a new trial in this family.

## What it had to do without

- **Implied volatility.** The source reads volatility from Bitcoin's options. This rule uses the last week's, which is the same for a quiet weekend night and for the hour of a US release.
- **An order book.** The last trade can be at the bid or at the ask, and up to an hour old. A gap read from it can be a gap that nobody can trade at.
- **The venue that resolves the market.** The markets resolve on Binance's BTC/USDT minute candle at noon. The rule reads Coinbase's hourly BTC-USD close.

## Datasets that would make it better

Listed under `wanted` in the spec: Bitcoin's option prices, for the implied volatility; a historical order book of these markets; and Binance's BTC/USDT minute bars.

## Literature issues opened

- Portnaya (2026), prediction markets against option prices: #2331.
