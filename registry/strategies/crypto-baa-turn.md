# BTC and ETH while the Baa spread is calm or tightening, checked weekly

Draw `draw-1209094915`: a revision of `crypto-baa-regime`, for a weekly strategy in the crypto market. It is trial 4 of the family `crypto-credit-calm`. This thesis was written before any test.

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
