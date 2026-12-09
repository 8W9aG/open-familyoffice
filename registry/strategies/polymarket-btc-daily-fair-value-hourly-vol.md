# Buy the cheap side of Polymarket's daily Bitcoin markets, with a volatility for each hour of the day

Draw `draw-1209203541`: a revise draw for an hourly strategy in the prediction markets market, of `polymarket-btc-daily-fair-value`. This thesis was written before any test. It is a new trial in the family `polymarket-btc-daily-fair-value`.

## In brief

- **Claim:** A volatility for each hour of the day makes the first unit's chance accurate enough that a side below it is cheap.
- **Rule:** Each hour, buy a side that last traded 5c or more below the chance from Bitcoin's move and the variance of each hour left, at 10c to 90c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.01 and -12.9% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 60.7%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-fair-value-hourly-vol --family` replayed the rule on the series' markets from 16 March 2025 to 5 December 2026 (630 days), with the parameters above and with no others. The rule is `open_familyoffice/strategies/polymarket/polymarket_btc_daily_fair_value_hourly_vol.py`, with its tests in `tests/test_polymarket_btc_daily_fair_value_hourly_vol.py`. It shares the first unit's order loop, which this PR moved into `buys` in that unit's module with no change to its rule. That change of code made the first unit's record old, so the first unit ran again and gave the same numbers, now over 2 trials.

The harness could not run either member first: each needs a current record of the other. So the first unit ran with this spec set aside, then this unit ran with `--family`.

## The result

**Rejected.** The bankroll lost 12.9% a year (21.2% in all), against bills' 4.0% a year. Its Sharpe ratio is -0.01, its drawdown 60.7%, and its deflated Sharpe ratio 0.26 over 2 trials, under the level of 0.95. StepM doesn't reject a zero alpha. Its mean excess over bills is -0.0009% a day. Its mean gross exposure is 0.96%, under the harness's least of 1%. 518 of 3,401 hourly orders filled, and the fees were 4.1% of the starting capital.

It lost much less than the first unit's 62.0% a year. But that is not because its chance was better.

**After the source.** The Sharpe ratio is +0.09 over the 459 days before 17 June 2026 and -0.08 over the 171 days after it. The mean excess over bills is +0.005% and -0.018% a day. No edge held after the source.

**The thesis didn't hold.** A separate check read the same markets and the same Coinbase bars. It is not a trial. Over the 13,976 hours with a fresh trade, the Brier score is 0.1836 for this chance, 0.1822 for the first unit's flat chance, and 0.1782 for the last price. A lower score is better. So the volatility for each hour of the day made the chance worse, not better, and the market's price is still the best forecast of the three. The expected result, a Brier score below the price's, failed, and the return a year is below bills'. That is the refutation that the thesis gave.

**Why it lost less.** The check also took the first signal in each market (520 markets). The mean chance of the side bought was 48.3%, its last price 41.4c, and it won 44.4% of the time. So this rule bought cheaper sides than the first unit (51.5c), and its chance was 3.9 points too high, against 7.6 for the first unit. The side won 3 points more often than its last price, but the fill costs about 2c more than the last trade, and the fee takes more. A cheap side that wins a little more often than its price is the favourite-longshot pattern turned round, and it was seen after the test. A rule built on it is a new trial in this family.

The hours from 6 to 12 before the end, where the first unit lost most, are still the worst: 82 signals, a mean chance of 41.5%, a price of 35.2c and a win rate of 39.0%.

## What it had to do without

- **Implied volatility.** This chance still reads the past: 28 days of each hour of the day. Options would give the market's own view of the hours to come, with the releases in them.
- **A weekday and a weekend profile.** Each hour of the day pools weekdays and weekends. With 28 days, a profile for each hour of the week would have 4 returns in each hour.
- **An order book**, and **the venue that resolves the market**, as for the first unit.

## Datasets that would make it better

Listed under `wanted` in the spec: Bitcoin's option prices, for the implied volatility; a historical order book of these markets; and Binance's BTC/USDT minute bars. They are the first unit's, because its gaps are still the model's error and the fill's cost.

## Literature issues opened

None. The main source, Portnaya (2026), has #2331. No new source was read, because this run was unattended.
