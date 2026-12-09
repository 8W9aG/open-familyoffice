# BTC and ETH while the smoothed Baa spread is below its one-year mean, checked weekly

Draw `draw-1204163809`: a revision of `crypto-baa-calm`, for a weekly strategy in the crypto market. It is trial 3 of the family `crypto-credit-calm`. This thesis was written before any test.

## In brief

- **Claim:** A slow credit-regime gate keeps crypto out of credit stress and loses less return than a noisy monthly-change gate.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the Baa spread's 20-day mean is at or below its 250-day mean, else bills.
- **Result:** Sharpe +0.92 against 1/N's +0.98 from 2015 to 2026, with a drawdown of 76% against 89%; rejected.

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

## The result

**Note, 2026-12-09 (#2297): the verdict is now rejected, not candidate.** The rule's own returns did not change. It reads `BAA10Y`, whose known times were right. But its DSR also reads the returns of its family's other trials. One of them, `crypto-credit-calm`, read FRED's high-yield spread before FRED posted it. With the right times, that trial's Sharpe ratio falls from +0.13 to −0.19. The family's Sharpe ratios are then further apart, so the best of three trials is more likely to be luck. The DSR is 0.882, against 0.957 on the same data with the early times. The level is 0.95. The thesis was refuted before, and still is. The text below is from the run before the change.

The test: `scripts/backtest.py crypto-baa-regime`, on daily prices from 2015-07-28 to 2026-12-03 (4,147 periods), with idle cash at the three-month bill rate and UK tax. ETH-USD joins when it lists. The family was rerun with `--family`. The verdicts of `crypto-baa-calm` (candidate) and `crypto-credit-calm` (rejected) did not change.

**Verdict label: candidate.** The deflated Sharpe ratio of its excess over bills is 0.961 against the level 0.95, over 3 trials. It is not a "paper trade": StepM doesn't reject zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is −0.000448 a period.

| Metric | Strategy, net | Parent `crypto-baa-calm` | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- | --- |
| A year | +47.8% | +47.9% | +57.8% | +55.9% |
| Volatility | 58.8% | 54.5% | 66.5% | |
| Sharpe ratio | +0.92 | +0.95 | +0.99 | +0.98 |
| Max drawdown | −76.4% | −74.8% | −83.8% | −88.7% |

- Costs: 7% of the Sharpe ratio before costs, against the parent's 25%. Turnover: 0.8% of the book a period, against the parent's 3.1%. The slower gate did what it was meant to do for trading.
- Mean gross exposure: 59%; time in market: 59%. Capital efficiency: 0.92.
- Beta: 0.63 to the benchmark, 0.57 to the market; 0.76 to the market when it falls and 0.36 when it rises. So the gate was in the market more on the market's down days than on its up days.
- Factors: the alpha after the Fama–French five factors and momentum is +53% a year (standard error 19%), over 2,811 periods. The factors explain 5% of its variance. The loading on profitability (RMW) is −0.63 (standard error 0.16): the coins move against quality stocks.
- Crisis windows: it covers the Covid crash, but not LTCM and Russia, nor the financial crisis.
- Time in market by year, estimated from the days with a return larger than bills': about 94% in 2017 and 96% in 2021, but 22% in 2019, 34% in 2020 and 19% in 2025. The gate was shut in most of 2022 (22% in the market), as expected, but also in the rallies of 2019, 2020 and 2025.

There is no source with a date, so there is no out-of-sample check after a source.

**The thesis didn't hold.** The drawdown is smaller than 1/N's, 76% against 89%, and the gate traded a quarter as much as the parent's. But the Sharpe ratio, +0.92, is below 1/N's +0.98, and also below the parent's +0.95, which the thesis named as a refutation. The noise of the 20-day change was not the cause of the parent's failure. A gate that is slow to open stays shut through the start of each recovery, when the spread is still above its one-year mean but the coins have turned, and those recoveries are where much of the coins' return is. After three trials, the credit spread lowers the coins' drawdown but adds no return for the risk. A further trial should not tune the windows of this gate again: that would only add trials to a family whose signal has not shown an edge.

## What it had to do without

- **A high-yield spread.** As in the parent, the Baa spread is investment grade. FRED serves only three years of the ICE BofA high-yield spread (#1895). The parent `crypto-credit-calm` records it under `wanted`.
- **Estimated costs.** The coins' spread is estimated from each bar's range (#1175), so the costs can be too high or too low.
- **Survivors.** BTC and ETH are the two coins that lasted. A gate tested on them can't show what it would do for coins that failed.

No literature issue was opened: open issues already cover the sources (#1896, #1897, #1158).
