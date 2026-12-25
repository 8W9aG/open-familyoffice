# BTC and ETH while the Nasdaq-100 is above its 200-day mean, checked monthly

Draw `draw-1205005731`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Crypto falls with stocks since 2020, so holding it only while the Nasdaq-100 trends up beats holding it always.
- **Rule:** At the start of each month, hold BTC-USD and ETH-USD while QQQ closes above its 200-day mean, else bills.
- **Result:** Sharpe +1.06 against 1/N's +0.99 from 2015 to 2026, with a drawdown of 75% against 89%; candidate.

## The claim

Since 2020, bitcoin and ether move with technology stocks. So their worst months come while the stock market's own trend is down. At the start of each month, hold BTC-USD and ETH-USD in equal shares while the Nasdaq-100 ETF (QQQ) closes above its mean of the last 200 trading days, and hold three-month bills while it closes below. Out of the market in equity downtrends, the rule avoids the coins' longest falls, such as 2022, so its Sharpe ratio is higher and its drawdown smaller than holding both coins.

## The mechanism

Crypto's marginal buyers since 2020 are funds and leveraged traders that also hold growth stocks, and both assets are long-duration bets on easy money. When money tightens or growth expectations fall, these holders cut risk across the book, and they sell crypto with their technology stocks. An equity downtrend marks such a spell, and spells of this type last for months, so the trend at the start of a month forecasts the next month. The trend gate reads a different thing from a fear gate such as the VIX (`crypto-vix-calm`): the VIX reads how much the market expects to move, and the trend reads where it went. The ones who lose to the rule are the holders who sell into the deleveraging late, and the buyers who catch the falling coins too early.

## The sources

- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Published 11 January 2022, as the IMF's page states it. The page doesn't state the sample's last day, so the spec gives only the publication date. It finds that the correlation of bitcoin with the S&P 500 and the spillovers between them rose after the start of COVID-19. The note doesn't test a trading rule. The trend gate is this unit's own reading of its result.
- Faber, M. (2013). A quantitative approach to tactical asset allocation. The 10-month (about 200-trading-day) mean as a trend filter comes from here. Here it is applied to the signal asset, not to the asset held.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. They find crypto returns had little exposure to stock-market factors before 2018. That is the contrary view: if it still holds, the gate only costs return.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Yahoo's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month.
- Data: Yahoo Finance's daily close of QQQ, read only as a signal. QQQ isn't held.
- Signal: hold both coins while `QQQ close > mean(QQQ close, window)`, with `window: 200` of QQQ's own daily closes (about ten months of US trading days).
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return near or below 1/N's, but a higher Sharpe ratio and a much smaller maximum drawdown. The rule should be out of the market in most of 2022, and in the falls of late 2018 and early 2020 after their first weeks.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's, or if the mean excess over 1/N after the source's date (11 January 2022) isn't above 0. A deflated Sharpe ratio below the harness's level also refutes it as a candidate.

## The result

The test: `scripts/backtest.py crypto-nasdaq-trend`, on Yahoo's daily prices from 2015-08-02 to 2026-12-04 (4,143 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000078 a period, so it isn't a paper trade.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +60.5% | +56.4% | +54.6% |
| Sharpe ratio | 1.02 | 0.97 | 0.97 |
| Maximum drawdown | −74.9% | −83.8% | −88.7% |

The gate was open 80% of the time, and its beta to the benchmark is 0.80. Costs take 5% of the Sharpe ratio before costs, well within Carver's limit of a third: the gate seldom switches.

**The thesis failed on its own test.** Two of its three conditions held: the Sharpe ratio, 1.02, is above 1/N's 0.97, and the maximum drawdown, −74.9%, is smaller than 1/N's −88.7%. The third did not: after the source's date, the mean excess over 1/N is below 0.

**After the source.** Iyer's note was published on 11 January 2022, and 1,788 periods come after it. There the Sharpe ratio is 0.20 against the benchmark's 0.28, and the mean excess is −0.015% a period. Before it, the Sharpe ratio is 1.47 against 1.41. So the whole edge comes from before the note, when the crypto-equity link was weakest by the note's own account. That is the reverse of what the mechanism predicts.

What the daily record shows:

- The gate was shut for most of 2022: the book held the coins on 9% of that year's days. So it did avoid the 2022 fall, as expected.
- The worst drawdown, −74.9%, runs from 13 January 2018 to 4 March 2019. QQQ stayed above its 200-day mean through most of crypto's 2018 bust, so the gate held the coins while they fell. An equity trend doesn't catch a crash that starts in crypto.
- The lost return after 2022 is likely the coins' rebounds that began while QQQ was still below its mean, such as early 2023, but this write-up doesn't measure each one.

So the trend of stocks protects crypto from falls that start in stocks, and not from its own. After 2022, the months it missed cost more than the falls it avoided.

**Note, 2026-12-14.** The revision `crypto-nasdaq-trend-two-votes` makes this a family of 2 trials. On the rerun, with data to 12 December 2026, the Sharpe ratio is +1.07 against 1/N's +1.01, and StepM no longer rejects zero alpha. The verdict stays candidate.

## What it did without

- The note tests no trading rule. The trend gate is this unit's own reading of its spillover result, and the 200-day window is Faber's, set before the test and not searched.
- Both coins are survivors, with Yahoo's prices and a spread estimated from daily ranges. Buy and hold holds BTC-USD alone until ETH-USD lists, and 1/N holds each from its listing.
- QQQ's close is read on the coins' bars, so at weekends the gate reads Friday's close. It acts only on the first bar of each month, so this matters only when a month starts at a weekend.
- The sample has about 11 years, and a single long equity downtrend (2022). One spell decides most of the result.

The `wanted` entry in the spec asks for quoted exchange spreads. Costs are small here, so they would change the result little.

## Literature issues

- Iyer (2022): #1593, already open.
- Faber (2007, 2013): #1185, already open.
- Liu and Tsyvinski (2021): covered by `docs/literature/crypto-risk-factors.md`.
