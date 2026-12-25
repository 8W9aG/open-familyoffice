# Crypto at the turn of the month

Draw `draw-1203100335`: an explore draw for a daily strategy in the crypto market. The draw suggested `BTC-USD`, `ETH-USD` and `BITO` on `yahoo-finance`. No unit in the registry tests a calendar effect in crypto. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin and ether earn more on the last day of a month and the first three days of the next than on other days.
- **Rule:** Hold BTC-USD and ETH-USD long on the month's last calendar day and the next month's first three, else bills.
- **Result:** Sharpe −0.80 against the 1/N book's +0.99 from 2015 to 2026, with a drawdown of 91% against 89%; rejected.

## The claim

Bitcoin and ether earn more in the four days around the turn of each calendar month than on the other days. So hold BTC-USD and ETH-USD long, in equal shares, on the last day of each month and the first three days of the next, and hold bills on all other days. This rule earns more a unit of risk, after costs, than holding the two coins all the time.

## The mechanism

In equities, the turn-of-the-month effect is explained by flows: salaries, pension contributions and fund inflows are paid at the month's end and invested in the first days of the next month (Ogden 1990; McConnell and Xu 2008). Crypto has its own month-end flows: recurring purchases on retail exchanges that many holders schedule for payday, and monthly rebalances of crypto funds and, since 2024, spot ETFs. If these buyers are not matched by sellers who time the calendar, prices rise in the days after their orders.

The traders who lose to the rule are the scheduled buyers, who pay a higher price because they buy on a calendar day, not at a chosen price. The rule holds the coins only when that demand comes in, and earns bills otherwise.

There is a reason to expect less here than in equities. Crypto trades every day, has no settlement cycle tied to month-end, and has few institutional holders whose payments are monthly. So the effect may be small or absent.

## The sources

- Kumar, S. (2022). Turn-of-the-month effect in cryptocurrencies. *Managerial Finance* 48(5): 821–829. <https://doi.org/10.1108/MF-02-2022-0084>. This is the main source. Its abstract says that its sample runs "from August 2015 to August 2021", that turn-of-the-month returns are higher than other returns in bitcoin, ether and litecoin, and that a trading strategy on the effect "annually outperforms the buy-and-hold strategy for BIT by 21.77% and for LIT by 47.10%". Its page dates the article March 18 2022. It doesn't give the last day of its data, only the month, so the spec gives only the publication date, 2022-03-18. Its full text is behind Emerald's login, so its exact window and rule weren't read.
- Vasileiou, E. (2023). Turn-of-the-month effect in bitcoin and ethereum. *International Journal of Banking, Accounting and Finance*. <https://doi.org/10.1504/IJBAAF.2023.129336>. Its abstract (as a search result shows it) says that the most profitable four-day spans cross the month's end, and that the effect gives better risk-adjusted returns but not always more return than buy-and-hold. Not read in full.
- Kinateder, H. and Papavassiliou, V. G. (2021). Calendar effects in Bitcoin returns and volatility. *Finance Research Letters*. Not read; listed for the literature review.
- The equity window comes from Lakonishok and Smidt (1988) and McConnell and Xu (2008), as `equity-turn-of-month` uses it.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, daily bars from Yahoo Finance, which include weekends.
- The window: the month's last calendar day (`t = −1`) and its first three calendar days (`t = +1`, `+2`, `+3`). This is the canonical equity window, `[−1, +3]`, on calendar days, because crypto trades every day. It wasn't tuned.
- Condition (`when`): `month_end(all) <= 3 or month_start(all) <= 1`.
  - Under the harness's daily timing (`registry/README.md`, *When a rule acts*), a rule that acts on day `d` reads the bars closed by `d`'s start (to day `d − 1`), fills at `d`'s close, and holds the return of day `d + 1`.
  - So `month_end(all) <= 3` holds when the newest closed bar is day `−3`, `−2` or `−1`, and the rule holds the returns of `t = −1`, `+1` and `+2`. `month_start(all) <= 1` holds when the newest closed bar is day `+1`, and the rule holds the return of `t = +3`. This is the same mapping as `equity-turn-of-month`, with `all` in place of `weekdays`.
- Sizing: equal weights, long only. Bills (DTB3) on all other days.
- Parameters: `end_days: 3`, `start_days: 1`. One trial.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

- **Expected:** a mean daily return in the window well above the mean on other days, and a Sharpe ratio above the 1/N book's, since the rule is in the market about 4 days in 30 (13% of days) and so carries far less risk. Turnover is about 2 round trips a month, which is cheap against the effect that the source reports.
- **Refuted:** a Sharpe ratio at or below the 1/N book's after costs, or a mean excess over the benchmark after 2022-03-18 that isn't above 0 (the harness's `after the source` check).

## The test

`uv run python scripts/backtest.py crypto-turn-of-month`, on Yahoo Finance daily bars for `BTC-USD` (from 2014-09-18) and `ETH-USD` (from its listing), from 2014-09-19 to 2026-12-03 (4,459 days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175). UK tax applies. The benchmark is 1/N of the two coins held long, and BTC-USD held alone is the competitor. One trial.

## The result

**Rejected.** The record is `backtests/crypto-turn-of-month.json`.

| | Strategy, net | 1/N | BTC-USD held |
|---|---|---|---|
| Return a year | −14.1% | +45.0% | +49.8% |
| Sharpe ratio | −0.59 | +0.89 | +0.91 |
| Max drawdown | −87.7% | −88.6% | −83.4% |

- The rule was in the market on 13.2% of days, as planned. Its deflated Sharpe ratio is 0.021 over 1 trial, against the level 0.95. StepM doesn't reject a zero alpha. Its mean excess over the benchmark is −0.20% a day.
- **The costs.** The harness's `trading speed` check says that costs take 189% of the Sharpe ratio before costs. On the entry's day, the strategy's mean return is −1.19%, against the 1/N book's +0.16% on the same days. Most of that is the entry's cost under the range-based spread estimate, which is wide for these coins.
- **After the source** (`after the source` check, split at the publication, 2022-03-18). Before it: Sharpe +0.18 against the benchmark's +1.20 (2,738 days). After it: Sharpe −1.96 against +0.40 (1,721 days).

**A diagnostic of the window, before costs.** This is the 1/N book's mean daily return by the day's place in its month, from the record's series, not a further trial:

| Day | −3 | −2 | −1 | +1 | +2 | +3 | others |
|---|---|---|---|---|---|---|---|
| Mean | +0.16% | +0.23% | +0.16% | +0.50% | +0.60% | +0.20% | +0.14% |
| t | +0.68 | +1.00 | +0.63 | +2.14 | +2.20 | +0.78 | +2.30 |

| Span | Window (−1 to +3) | Other days |
|---|---|---|
| Before 2022-03-18 | +0.69% a day (360 days) | +0.18% |
| After 2022-03-18 | −0.15% a day (228 days) | +0.09% |

**Did the thesis hold? No.** Before the source's publication, the window earned more than other days before costs, mostly on the month's first two days. That is the effect that Kumar (2022) reports, in about the same sample. After publication, the window earned less than other days. With range-estimated costs of about 1% for each entry, the rule lost money even when the effect was there. So the effect was either a feature of the 2015–2021 sample or was traded away. Neither the costs nor the decay favours the thesis.

## What it did without

- **Quoted spreads.** The harness estimates crypto spreads from each bar's range (#1175). That estimate is likely too wide for BTC-USD and ETH-USD on large venues after about 2018, so the costs here may be too high. But the gross result after publication is negative, so a smaller cost would not save the rule.
- **Survivors.** Both coins are survivors (#231), and they trade on unregulated venues.
- **The source's own rule.** Kumar's full text is behind a login, so its exact window and its rule weren't read. The rule here uses the canonical equity window, `[−1, +3]`, on calendar days.
- **The sample end.** The source gives only the month, August 2021, so the split is at the publication.

## Datasets wanted

`crypto-quoted-spreads` (Kaiko or Coinbase Advanced, paid), under `wanted` in the YAML: historical quoted spreads would replace the range estimate.

## Literature issues opened

- #1644: Kumar (2022), *Turn-of-the-month effect in cryptocurrencies*.
- #1645: Vasileiou (2023), *Turn-of-the-month effect in bitcoin and ethereum*.
- #1646: Kinateder and Papavassiliou (2021), *Calendar effects in Bitcoin returns and volatility*.
- #1647: Ogden (1990), *Turn-of-month evaluations of liquid profits and stock returns*.
- Lakonishok and Smidt (1988) and McConnell and Xu (2008) have open issues already (#1313, #1314).

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-07-22, not 2014-09-19. The Sharpe ratio went from -0.59 to -0.71. The verdict doesn't change: rejected.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −0.81 to −0.80, and the largest drawdown goes from 91.7% to 91.3%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
