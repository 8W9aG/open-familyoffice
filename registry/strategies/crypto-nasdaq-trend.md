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
