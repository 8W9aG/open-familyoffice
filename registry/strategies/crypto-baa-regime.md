# BTC and ETH while the smoothed Baa spread is below its one-year mean, checked weekly

Draw `draw-1204163809`: a revision of `crypto-baa-calm`, for a weekly strategy in the crypto market. It is trial 3 of the family `crypto-credit-calm`. This thesis was written before any test.

## What failed in `crypto-baa-calm`

Its gate compared the Baa spread with its own level 20 daily values earlier. Its drawdown was smaller than 1/N's (75% against 89%), but its Sharpe ratio, +0.95, was below 1/N's +0.98, so the thesis didn't hold. The gate cut the volatility by about as much as the return. The write-up named the cause it suspected: the Baa spread is investment grade and widens by less than a high-yield spread, so a 20-day change in it is noisy. A noisy gate shuts on small rises in calm spells, misses rallies, and trades the whole book at each switch.

## The claim

A slower gate that reads the spread's regime, not its last month's change, keeps the drawdown control and loses less of the return. At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while the 20-day mean of the Baa spread (`fred/BAA10Y`) is at or below its 250-day mean, and hold three-month bills while it is above. Its Sharpe ratio is then higher than 1/N's and its drawdown smaller.

## The mechanism

As in the parent. A credit spread rises when the balance sheets of dealers, funds and leveraged traders shrink, and they cut their riskiest positions first. Crypto has no cash flows to anchor its price and is held with high margin, so it depends more than other assets on their risk appetite. Spells of credit stress last for months (2018, 2020, 2022). A spread above its one-year mean marks such a spell. The 20-day mean removes day-to-day noise, so the gate switches only when the level moves by more than its usual noise. The losers are the leveraged holders who must sell into a widening and buy back late.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4).
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. The contrary view: crypto had little exposure to traditional factors before 2018.
- `crypto-baa-calm` and `crypto-credit-calm`: the earlier trials of the family.

No source tests this exact rule, so the spec sets no `source`, and there is no sample end or publication date to split at.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Signal: hold both coins while `mean(series(fred.BAA10Y), smooth) <= mean(series(fred.BAA10Y), year)`, with `smooth: 20` and `year: 250` daily values of the series.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`, so this is trial 3 of the family.

## The result expected, and what refutes it

Expected: a total return near 1/N's, a Sharpe ratio above 1/N's, and a smaller maximum drawdown. The gate should be shut through most of 2022 and in the spring of 2020, and open through most of 2017, 2021 and 2023–2024. Turnover should be below the parent's 3.1% of the book a period.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. A deflated Sharpe ratio below the harness's level over the family's three trials also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean that the gate trades too often for its edge.
