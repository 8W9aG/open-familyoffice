# BTC and ETH while US financial conditions are calm or loosening, checked weekly

## In brief

- **Claim:** Crypto loses while US financial conditions tighten, so a gate on the Chicago Fed's NFCI keeps the coins out of that stress better than a gate on the Baa spread.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the NFCI's 4-week mean is at or below its 52-week mean or its value 4 weeks earlier, else bills.
- **Result:** Sharpe +1.06 against 1/N's +1.00 from 2015 to 2026, with a drawdown of 90% against 89%; rejected.

## What failed in `crypto-baa-turn`

`crypto-baa-turn` (trial 4 of the `crypto-credit-calm` family) held BTC-USD and ETH-USD while the 20-day mean of the Baa spread (`fred/BAA10Y`) was at or below its 250-day mean, or at or below its own value 20 daily values earlier. Its Sharpe ratio, +0.96, was above 1/N's +0.93, and its drawdown, 80%, was smaller than 1/N's 89%. But it was rejected: the deflated Sharpe ratio over the family's four trials was below the level 0.95, and the mean excess over 1/N after costs and tax was below zero. Its write-up named the limit of the family. After four gates on one investment-grade spread, the Baa spread has not shown an edge for the coins. A next trial should bring a new input, not a new gate on `BAA10Y`. It named a long high-yield spread, which the registry doesn't have (FRED serves only three years of it, #1895).

## The claim

The Baa spread measures one part of the stress that shuts the coins' funding: the price of investment-grade corporate credit. The Chicago Fed's National Financial Conditions Index (`fred/NFCI`) is a weekly, market-wide measure of the same stress. It combines 105 indicators of risk (spreads and volatility), credit (lending standards and conditions) and leverage (debt and equity measures of the financial sector), and it has a long history with vintages. So put the NFCI in place of the Baa spread, and keep `crypto-baa-turn`'s gate unchanged. At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while either of these is true:

- the 4-week mean of the NFCI is at or below its 52-week mean (calm conditions), or
- the 4-week mean of the NFCI is at or below its own value 4 weekly values earlier (conditions are not tightening).

Hold three-month bills otherwise, that is, only while conditions are tighter than over the past year and still tightening. The Sharpe ratio is then higher than 1/N's, and the drawdown smaller.

## The mechanism

As in the family. When the balance sheets of dealers, funds and leveraged traders shrink, they cut their riskiest positions first. Crypto has no cash flows to anchor its price and is held with high margin, so it depends more than other assets on their risk appetite. The loss comes while the balance sheets shrink. The NFCI's leverage and risk subindices measure that shrinkage more directly than one credit spread does: they include the volatility of equity, the repo and commercial-paper markets, and the leverage of broker-dealers. So a gate on the NFCI should shut earlier and more surely in a deleveraging that does not start in corporate credit, such as the crypto-specific stresses of 2018 and 2022 when rates rose and funding tightened. The losers are the leveraged holders who must sell into a tightening, and the holders who wait for calm to buy back.

## The sources

- `crypto-credit-calm`, `crypto-baa-calm`, `crypto-baa-regime` and `crypto-baa-turn`: the earlier trials of the family. This unit is trial 5.
- `commodity-etfs-financial-conditions` and `hyg-financial-conditions-easing`: the registry's two other units on the NFCI. Both held an asset while the NFCI fell over 4 weekly values. The first was a candidate under protocol version 9 (Sharpe +0.35 against buy and hold's +0.50); the second was rejected (−0.02 against HYG's +0.25).
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6). Intermediary leverage prices risky assets. Cited by the family; an open issue covers it.

This is an unattended run, so it adds no outside source (#1528). No paper in `docs/literature/` tests the NFCI against crypto. No source tests this exact rule, so the spec sets no `source`, and there is no sample end or publication date to split at.

## What the dependency graph says

There is no research report on BTC-USD, ETH-USD or the NFCI in `docs/tickers/`. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) suggests no edge onto BTC-USD or ETH-USD, and none from `fred/NFCI`. This rule uses no edge of the dependency graph.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `NFCI`, weekly, read as known then through ALFRED's vintages. The Chicago Fed revises the whole index each week, so the vintages matter.
- Signal: with `s = mean(series(fred.NFCI), smooth)`, hold both coins while `s <= mean(series(fred.NFCI), year)` or `s <= lag(s, month)`, with `smooth: 4`, `year: 52` and `month: 4` weekly values of the series. These are `crypto-baa-turn`'s windows in calendar time (a month, a year and a month), counted in the NFCI's weekly values. None is tuned.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`, so this is trial 5 of the family.

## The result expected, and what refutes it

Expected: a time in the market near `crypto-baa-turn`'s 76%, with the gate shut in more of 2018 and 2022, when the NFCI tightened with rates while the Baa spread paused. The Sharpe ratio should be above 1/N's, the maximum drawdown smaller than 1/N's, and the mean excess over 1/N after costs and tax above zero. Turnover should stay near `crypto-baa-turn`'s 1.3% of the book a period, as the NFCI is weekly and smoothed.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. A deflated Sharpe ratio below the harness's level over the family's five trials also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean that the gate trades too often for its edge.

## The result

The test: `scripts/backtest.py crypto-nfci-turn`, on daily prices from 2015-07-28 to 2026-12-16 (4,160 periods), with idle cash at the three-month bill rate and UK tax. ETH-USD joins when it lists. The family was rerun with `--family` on the same data. No member's verdict changed: `crypto-credit-calm`, `crypto-baa-calm`, `crypto-baa-regime` and `crypto-baa-turn` stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio of its excess over bills is 0.917 against the level 0.95, over 5 trials. StepM doesn't reject zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000263 a period, and the maximum drawdown, 89.7%, is over the cap of 50%.

On the same data, to 2026-12-16:

| Metric | Strategy, net | `crypto-baa-turn` | 1/N of the two |
| --- | --- | --- | --- |
| A year | +59.9% | +52.5% | +54.5% |
| Volatility | 64.5% | | |
| Sharpe ratio | +1.08 | +0.99 | +0.99 |
| Max drawdown | −89.7% | −79.6% | −88.7% |

- Costs: 9% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover: 1.2% of the book a period, near `crypto-baa-turn`'s 1.3%.
- Mean gross exposure: 77%; time in market: 78%, against `crypto-baa-turn`'s 76%. Capital efficiency: 0.85.
- Beta: 0.78 to the benchmark, 0.73 to the market; 0.90 to the market when it falls and 0.55 when it rises. As in the rest of the family, the gate is in the market more on the market's down days than on its up days.
- Factors: the alpha after the Fama–French five factors and momentum is +59% a year (standard error 20%), over 2,817 periods. The factors explain 5% of its variance. The loading on profitability (RMW) is −0.49 (standard error 0.15).
- In the market against 1/N: the in-market return is +0.240% a period against the benchmark's +0.250%, and the exposure null's p-value is 0.35, so time out of the market did not choose better days than chance.
- Crisis windows: it covers the Covid crash, but not LTCM and Russia, nor the financial crisis.
- Time in market by year, from the harness's holding spans, against `crypto-baa-turn`: 2017 100% (100%), 2018 75% (65%), 2019 77% (62%), 2020 85% (73%), 2022 28% (54%), 2025 88% (57%). The NFCI gate shut for most of 2022, as expected, and stayed open more in the recoveries. But it was open for three quarters of 2018, when the coins fell most.

There is no source with a date, so there is no out-of-sample check after a source.

**The thesis is refuted.** The Sharpe ratio, +1.08, is above 1/N's +0.99, the best of the family's five trials. But the maximum drawdown, 89.7%, is not smaller than 1/N's 88.7%, and the thesis named that as a refutation. The gate was open for three quarters of 2018, the year of the coins' deepest fall. That fall began inside crypto, not in US funding markets, so a gate on US financial conditions stayed open for most of it. The gate did shut in 2022, when US conditions and the coins turned together. The higher Sharpe ratio comes from more time in the rallies, not from a smaller loss. Over five trials, the deflated Sharpe ratio, 0.917, is below the level, and the mean excess over 1/N after costs and tax is below zero. So a gate on US credit or financial conditions, from either input, has not given the coins an edge that can be told from luck. A further trial in this family would need an input that sees stress inside crypto, such as funding rates or exchange flows, and that is a different thesis.

## What it had to do without

- **The NFCI's subindices.** FRED also serves the NFCI's risk, credit and leverage subindices (`NFCIRISK`, `NFCICREDIT`, `NFCILEVERAGE`). The registry has only the headline index. The leverage subindex is nearer the mechanism, but a gate on it would be a sixth trial, so it is recorded under `wanted` and not tested here.
- **A high-yield spread.** As in the family, FRED serves only three years of the ICE BofA high-yield spread (#1895). `crypto-credit-calm` records it under `wanted`.
- **Estimated costs.** The coins' spread is estimated from each bar's range (#1175), so the costs can be too high or too low.
- **Survivors.** BTC and ETH are the two coins that lasted. A gate tested on them can't show what it would do for coins that failed.

No literature issue was opened. The thesis cites no new outside source, and open issues already cover the family's sources (#1896, #1897, #1158).
