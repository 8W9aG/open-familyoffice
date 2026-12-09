# BTC and ETH while high-yield credit spreads aren't widening, checked weekly

Draw `draw-1204045433`: an explore draw for a weekly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Crypto falls when credit spreads widen, so holding it only while they don't beats holding it always.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the high-yield spread is at or below its level 20 observations earlier, else bills.
- **Result:** Sharpe −0.19 against 1/N's +0.03 from 2024 to 2026, with a drawdown of 63% against 69%; rejected.

## The claim

Bitcoin and ether are the most speculative assets that leveraged investors hold. When high-yield credit spreads widen, those investors lose risk-bearing capacity and cut their riskiest positions first. So at the start of each ISO week hold BTC-USD and ETH-USD in equal shares while the ICE BofA US High Yield option-adjusted spread is at or below its level 20 daily observations (about four weeks) earlier, and hold three-month bills while it is above. Out of the market while credit stress builds, the rule avoids part of the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins always.

## The mechanism

A credit spread is the price that the market asks to carry default risk. It rises when the balance sheets of dealers, funds and leveraged traders shrink, because they then need more pay for each unit of risk. Crypto has no cash flows to anchor its price, and margin on crypto venues is high, so it depends more than other assets on the risk appetite of those same holders. A widening of spreads over a month marks a spell in which risk is being cut, and such spells last for weeks. The rule earns by sidestepping that spell. It loses to holders who keep the coins through it, and it pays them when a widening reverses quickly and the coins rebound while the rule is in bills.

The VIX gate of `crypto-vix-calm` uses the same idea with equity fear and a monthly check. This rule reads the credit market, whose spreads tend to move before and longer than equity volatility, and it checks each week, so it can leave sooner. It is a new family: it isn't a revision of that unit.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4). Widening corporate credit spreads, mostly their excess bond premium, mark a fall in the risk-bearing capacity of financial intermediaries, and predict weaker activity and asset prices. Their sample isn't about crypto, so the spec doesn't name it as a `source` with dates.
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6). The leverage of broker-dealers prices assets: when it falls, risky assets fall most.
- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Since 2020, crypto moves with risk assets, as `crypto-vix-calm` cites.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. Crypto returns had little exposure to traditional factors before 2018. That is the contrary view: if it still holds, the credit gate only costs return.

No source tests this exact rule, so the spec sets no `source`, and there is no out-of-sample split by a source's date. The gate and its window are this unit's own.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's BAMLH0A0HYM2, the ICE BofA US High Yield Index option-adjusted spread, daily, read as known then through ALFRED's vintages.
- Signal: hold both coins while `series(fred.BAMLH0A0HYM2) <= lag(series(fred.BAMLH0A0HYM2), month)`, with `month: 20` daily observations of the spread (about four weeks of US trading days).
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return a little below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The gate should be shut in much of March 2020 and through the spread's widening in 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. The deflated Sharpe ratio below the harness's level also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean the weekly check trades too often for the edge it gives.

## The result

The test: `scripts/backtest.py crypto-credit-calm`, on Coinbase Exchange's daily prices from 2024-01-02 to 2026-12-03 (1,067 periods), with idle cash at the three-month bill rate and UK tax. The test starts in 2024 because FRED now serves only the last three years of the ICE BofA spread: its first value here is from 2023-11-28 (#1895).

**Note, 2026-12-09 (#2297): the numbers below come from reading the spread too early.** The store marked each value as known one day after its date, and FRED posts it during the next business day. With the right times, the Sharpe ratio is −0.19, against +0.13 with the early ones on the same data. The drawdown is 63%, against 51%. The DSR is 0.278, over 3 trials. The verdict is still rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.591 against the level 0.95, over 1 trial. StepM doesn't reject zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000027 a period.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +1.3% | −2.6% | −5.5% |
| Sharpe ratio | 0.14 | 0.13 | 0.17 |
| Maximum drawdown | −51.3% | −61.0% | −62.6% |

Its mean gross exposure is 60%: the gate was open three weeks in five. Its beta to the benchmark is 0.60.

**The thesis didn't hold.** The drawdown is smaller than 1/N's, as expected, and the return a year is higher, because the coins fell over the sample. But the Sharpe ratio, 0.14, is below 1/N's 0.17, which the thesis named as a refutation. So the gate cut the risk about as much as it cut the return, and it added nothing in risk terms.

There is no source with a date, so there is no out-of-sample check after a source.

## What it had to do without

- **A short sample with no crisis.** Three years, from 2024, cover none of the harness's crisis windows, and none of the crypto falls of 2018 and 2022 when credit spreads widened. That is where the gate was meant to earn. So this test can't tell a gate that works in stress from one that doesn't. The full ICE BofA history is under `wanted`. A free spread with full history, such as FRED's BAA10Y, would be a revision in this family, and so a new trial.
- **Estimated costs.** Costs take 68% of the Sharpe ratio before costs, over Carver's limit of a third. Each switch of the gate trades the whole book, and the coins' spread is estimated from each bar's range (#1175), so the net result is likely too low. Before costs, its Sharpe ratio would still be near 1/N's.
- **Survivors.** BTC and ETH are the two coins that lasted. A gate tested on them can't show what it would do for coins that failed.

## Issues opened

- Issue #1895: FRED serves only three years of ICE BofA spreads. This test found that `hyg-credit-spread-value` reads the same series through a 1,260-observation window, which never fills, so it has never held HYG.
- Issue #1896: a review of Gilchrist and Zakrajšek (2012).
- Issue #1897: a review of Adrian, Etula and Muir (2014).
- Iyer (2022) and Liu and Tsyvinski (2021) already have #1593 and #1158.
