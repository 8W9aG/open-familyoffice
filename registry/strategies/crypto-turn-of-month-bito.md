# Crypto at the turn of the month, through BITO

Draw `draw-1204161054`: a revise draw for a daily strategy in the crypto market, on `crypto-turn-of-month`. This unit is a new trial in that unit's family. This thesis was written before any test.

## The claim

Bitcoin earns more in the four trading days around the turn of each calendar month than on the other days, and the effect is large enough to earn money when it is traded through a cheap vehicle. So hold BITO, the ProShares Bitcoin Strategy ETF, on the last trading day of each month and the first three trading days of the next, and hold bills on all other days. This rule earns more a unit of risk, after costs, than holding BITO all the time.

## What failed before, and what this changes

`crypto-turn-of-month` held BTC-USD and ETH-USD on Coinbase Exchange in the window `[−1, +3]` on calendar days. It was rejected, with a Sharpe ratio of −0.71 against the 1/N book's +0.89. Its write-up gives two causes:

1. **Costs.** On Coinbase Advanced's Intro tier, each fill pays a fee of 0.5% to 0.9%, and the harness adds half of a spread estimated from each bar's range, which is wide for these coins. The `trading speed` check says that costs took 189% of the Sharpe ratio before costs. The rule enters and exits about once a month, so the costs come to more than 1% a month.
2. **Decay.** Before the source's publication (2022-03-18), the window earned +0.69% a day before costs, against +0.18% on other days. After it, the window earned −0.15% a day, against +0.09%.

This unit addresses the first cause. BITO trades on NYSE Arca. Its issuer gives a 30-day median bid/ask spread of 0.10% (read on 2026-12-03), and it pays the run's equity broker fees, not a crypto venue's fees. So a round trip costs about a tenth of what it cost on Coinbase. With these costs, the test measures the turn-of-the-month effect and not the costs.

This unit doesn't address the second cause. BITO started on 2021-10-18, five months before the source's publication, so almost all of its sample is after the source. This makes the test hard: it is mostly a test of whether the effect continued after publication, and the parent's diagnostic says it didn't for the spot coins. That is a fair test of the claim, not a reason to avoid it.

## The mechanism

As in the parent: month-end flows, such as recurring retail purchases scheduled for payday and the monthly rebalances of crypto funds and, since 2024, spot ETFs, come in at the turn of the month. If no sellers time the calendar against them, prices rise in the days after the orders. The scheduled buyers lose to the rule, because they buy on a calendar day and not at a chosen price. BITO holds front-month CME bitcoin futures, which follow spot bitcoin closely over a few days. BITO trades only on weekdays, so the window is counted in weekdays, as in `equity-turn-of-month`. Its first day's return includes the weekend's move in bitcoin when the month turns on a weekend.

## The sources

- Kumar, S. (2022). Turn-of-the-month effect in cryptocurrencies. *Managerial Finance* 48(5): 821–829. <https://doi.org/10.1108/MF-02-2022-0084>. This is the main source, as in the parent. Its abstract gives its sample as "from August 2015 to August 2021", which is a month and not a day, so the spec gives only its publication date, 2022-03-18.
- Vasileiou (2023), Kinateder and Papavassiliou (2021), Lakonishok and Smidt (1988) and McConnell and Xu (2008), as the parent cites them. Literature issues #1644 to #1647, #1313 and #1314 cover them.
- ProShares' BITO page, <https://www.proshares.com/our-etfs/strategic/bito>, for the 30-day median bid/ask spread (0.10%, as of 2026-12-03) and the inception date (2021-10-18).

## The exact rule

- Ticker: `BITO`, daily bars from Yahoo Finance.
- Condition (`when`): `month_end(weekdays) <= 3 or month_start(weekdays) <= 1`. This is the rule of `equity-turn-of-month`. Under the harness's daily timing, it holds the returns of the trading days `t = −1`, `+1`, `+2` and `+3`.
- Sizing: long only, the whole book in BITO in the window. Bills (DTB3) on all other days.
- Parameters: `end_days: 3`, `start_days: 1`, the canonical window, not tuned. One trial, the family's second.
- Benchmark: the default, BITO held long.

## The result expected, and what refutes it

- **Expected:** a mean daily return in the window above the mean on other days, and a Sharpe ratio above BITO held long. The rule is in the market about 4 days in 21 (19% of days).
- **Refuted:** a Sharpe ratio at or below BITO held long after costs, or a mean excess over the benchmark after 2022-03-18 that isn't above 0 (the harness's `after the source` check). The parent's diagnostic makes a refutation the likelier result.
