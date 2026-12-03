# Crypto at the turn of the month

Draw `draw-1203100335`: an explore draw for a daily strategy in the crypto market. The draw suggested `BTC-USD`, `ETH-USD` and `BITO` on `yahoo-finance`. No unit in the registry tests a calendar effect in crypto. This thesis was written before any test.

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
