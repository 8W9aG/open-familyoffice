# BTC and ETH while the Baa spread is calm or tightening, checked weekly

Draw `draw-1209094915`: a revision of `crypto-baa-regime`, for a weekly strategy in the crypto market. It is trial 4 of the family `crypto-credit-calm`. This thesis was written before any test.

## In brief

- **Claim:** Crypto loses in credit stress only while the spread still widens, so a regime gate that reopens when the spread turns keeps the drawdown control and more of the return.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the Baa spread's 20-day mean is at or below its 250-day mean or its value 20 days earlier, else bills.
- **Result:** Sharpe +0.96 against 1/N's +0.93 from 2015 to 2026, with a drawdown of 80% against 89%; rejected.

## What failed in `crypto-baa-regime`

Its gate held the coins only while the 20-day mean of the Baa spread (`fred/BAA10Y`) was at or below its 250-day mean. Its drawdown was smaller than 1/N's (76% against 89%), and it traded a quarter as much as its parent. But its Sharpe ratio, +0.92, was below 1/N's +0.98 and below the parent's +0.95. The write-up named the cause: a level gate is slow to open. After a widening, the spread stays above its one-year mean for months while it falls, and the coins turn up in that time. The gate was shut in much of the rallies of 2019, 2020 and 2025. The write-up also said that a further trial should not tune the windows again.

## The claim

The stress that hurts the coins is a spread that is high **and still widening**. A spread that is high but falling marks the start of a recovery, when dealers and funds take risk again. So keep the regime gate, with the same windows, and open it also while the spread tightens. At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while either of these is true:

- the 20-day mean of the Baa spread is at or below its 250-day mean (a calm regime, as in `crypto-baa-regime`), or
- the 20-day mean of the Baa spread is at or below its own value 20 daily values earlier (the spread is not widening).

Hold three-month bills otherwise, that is, only while the smoothed spread is above its one-year mean and higher than a month earlier. The Sharpe ratio is then higher than 1/N's, and the drawdown smaller.

## The mechanism

As in the parents. A credit spread widens when the balance sheets of dealers, funds and leveraged traders shrink, and they cut their riskiest positions first. Crypto has no cash flows to anchor its price and is held with high margin, so it depends more than other assets on their risk appetite. The loss comes while the balance sheets shrink, that is, while the spread widens. When the spread starts to fall, funding comes back, and the assets that fell most rise first. A gate that waits for the level to come back below its mean misses that rise. The losers are the leveraged holders who must sell into a widening, and the holders who wait for calm to buy back.

The new condition is the parent of `crypto-baa-regime`, `crypto-baa-calm`, applied to the smoothed spread and only in a stress regime. `crypto-baa-calm`'s change gate alone was noisy in calm spells (3.1% turnover a period). Here, in a calm regime the gate stays open whatever the change, so the change can shut it only in stress.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4).
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. The contrary view: crypto had little exposure to traditional factors before 2018.
- `crypto-credit-calm`, `crypto-baa-calm` and `crypto-baa-regime`: the earlier trials of the family.

No source tests this exact rule, so the spec sets no `source`, and there is no sample end or publication date to split at.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Signal: with `s = mean(series(fred.BAA10Y), smooth)`, hold both coins while `s <= mean(series(fred.BAA10Y), year)` or `s <= lag(s, month)`, with `smooth: 20`, `year: 250` and `month: 20` daily values of the series. These are the windows of the two parents; none is new.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`, so this is trial 4 of the family.

## The result expected, and what refutes it

Expected: more time in the market than `crypto-baa-regime`'s 59%, most of it added in 2019, 2020 and 2025, and a total return nearer 1/N's. The gate should still be shut in the widenings of 2018, March 2020 and 2022. The Sharpe ratio should be above 1/N's and the maximum drawdown smaller. Turnover should stay below `crypto-baa-calm`'s 3.1% of the book a period.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. A deflated Sharpe ratio below the harness's level over the family's four trials also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean that the gate trades too often for its edge.

## The result

The test: `scripts/backtest.py crypto-baa-turn`, on daily prices from 2015-07-28 to 2026-12-08 (4,152 periods), with idle cash at the three-month bill rate and UK tax. ETH-USD joins when it lists. The family was rerun with `--family` on the same data. No member's verdict changed: `crypto-credit-calm`, `crypto-baa-calm` and `crypto-baa-regime` stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio of its excess over bills is 0.888 against the level 0.95, over 4 trials. StepM doesn't reject zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is −0.000232 a period.

On the same data, to 2026-12-08:

| Metric | Strategy, net | `crypto-baa-regime` | `crypto-baa-calm` | 1/N of the two |
| --- | --- | --- | --- | --- |
| A year | +53.4% | +46.3% | +47.6% | +54.2% |
| Volatility | 64.1% | 58.9% | | |
| Sharpe ratio | +0.96 | +0.91 | +0.95 | +0.93 |
| Max drawdown | −79.6% | −76.4% | −74.8% | −88.7% |

1/N's Sharpe ratio is +0.93 here, not the +0.98 of the earlier write-ups, because the data now run to December 2026.

- Costs: 10% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover: 1.3% of the book a period, between `crypto-baa-regime`'s 0.8% and `crypto-baa-calm`'s 3.1%.
- Mean gross exposure: 76%; time in market: 76%, against `crypto-baa-regime`'s 59%. Capital efficiency: 0.81.
- Beta: 0.75 to the benchmark, 0.70 to the market; 0.92 to the market when it falls and 0.46 when it rises. As in the parent, the gate is in the market more on the market's down days than on its up days.
- Factors: the alpha after the Fama–French five factors and momentum is +59% a year (standard error 20%), over 2,833 periods. The factors explain 6% of its variance. The loading on profitability (RMW) is −0.69 (standard error 0.16).
- In the market against 1/N: the in-market return is +0.231% a period against the benchmark's +0.211%, but the exposure null's p-value is 0.18, so time out of the market did not choose better days than chance.
- Crisis windows: it covers the Covid crash, but not LTCM and Russia, nor the financial crisis.
- Time in market by year, estimated from the days with a return different from bills', against `crypto-baa-regime`: 2019 63% (23%), 2020 74% (37%), 2022 55% (24%), 2025 58% (21%). The new condition reopened the gate in the recoveries, as meant, but also for about a third of 2022, when the spread paused in a widening and the coins kept falling.

There is no source with a date, so there is no out-of-sample check after a source.

**The thesis held on its own terms, but not as a candidate.** The Sharpe ratio, +0.96, is above 1/N's +0.93, and the drawdown, 80%, is smaller than 1/N's 89%. The gate added back much of the time that `crypto-baa-regime` missed in 2019, 2020 and 2025. But the margin is 0.03 of Sharpe, with a lower return than 1/N's, and the deflated Sharpe ratio over the family's four trials is 0.888, below the level 0.95, which the thesis named as a refutation. The best of four gates on one spread is not far enough above the others to tell it from luck. The drawdown is still 80%: the gate cuts the depth of the worst falls by a little, not by much. After four trials, the Baa spread has not shown an edge for the coins that a further gate on it is likely to find. A next trial in this family should bring a new input, such as a high-yield spread with a long history (see below), not a new gate on `BAA10Y`.

## What it had to do without

- **A high-yield spread.** As in the parents, the Baa spread is investment grade. FRED serves only three years of the ICE BofA high-yield spread (#1895). `crypto-credit-calm` records it under `wanted`.
- **Estimated costs.** The coins' spread is estimated from each bar's range (#1175), so the costs can be too high or too low.
- **Survivors.** BTC and ETH are the two coins that lasted. A gate tested on them can't show what it would do for coins that failed.

No literature issue was opened: open issues already cover the sources (#1896, #1897, #1158).
