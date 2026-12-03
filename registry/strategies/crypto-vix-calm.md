# BTC and ETH while equity fear runs below its usual level, checked monthly

Draw `draw-1203062232`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## The claim

Since 2020, bitcoin and ether trade as risk assets: they fall with equities when fear in the stock market rises. So at the start of each month hold BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last year, and hold three-month bills while it is above. Out of the market in high-fear spells, the rule avoids the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins.

## The mechanism

Crypto's marginal buyers since 2020 are leveraged traders and funds that also hold equities. When equity volatility rises, those holders cut risk across the book, and margin calls on crypto exchanges force sales. So high stock-market fear spills over into crypto returns and volatility. A VIX above its usual level marks a spell in which risk is being cut, and spells of high VIX last for weeks to months, so last month's level forecasts the next month's. The ones who lose to the rule are the leveraged holders who sell into the deleveraging, and the buyers who catch the falling coins too early.

## The sources

- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Published 11 January 2022, as the IMF's page states it. The page doesn't state the sample's last day, so the spec gives only the publication date. It finds that spillovers from bitcoin to the S&P 500 and to emerging-market equities rose by about 8 to 10 percentage points after the start of COVID-19, from daily returns and volatility. The note doesn't test a VIX rule. The VIX here is the measure of equity fear that the rule reads.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. They find crypto returns had little exposure to stock-market factors before 2018. That is the contrary view: if it still holds, the VIX gate only costs return.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Yahoo's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month.
- Data: FRED's VIXCLS, the CBOE VIX's daily close, read as known then.
- Signal: hold both coins while `series(fred.VIXCLS) < median(series(fred.VIXCLS), year)`, with `year: 252` daily VIX values (one year of US trading days).
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The rule should be out of the market in most of March 2020 and 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's, or if the mean excess over 1/N after the source's date (11 January 2022) isn't above 0. The deflated Sharpe ratio below the harness's level also refutes it as a candidate.
