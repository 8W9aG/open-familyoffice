# BTC and ETH while the Baa credit spread isn't widening, checked weekly

Issue #1895: a revision of `crypto-credit-calm`, for a weekly strategy in the crypto market. It changes only the spread series. This thesis was written before any test.

## In brief

- **Claim:** Crypto falls when credit spreads widen, so holding it only while they don't beats holding it always.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the Baa spread is at or below its level 20 observations earlier, else bills.
- **Result:** Sharpe +0.95 against 1/N's +0.98 from 2015 to 2026, with a drawdown of 75% against 89%; rejected.

## What failed in `crypto-credit-calm`

It read the ICE BofA US High Yield option-adjusted spread (`fred/BAMLH0A0HYM2`), of which FRED now serves only the last three years. So its test started in 2024 and covered none of the crypto falls of 2018, 2020 and 2022, when credit spreads widened. Those are the spells that the gate is meant to avoid. Its Sharpe ratio, 0.14, was below 1/N's 0.17, but a test with no credit stress can't tell a gate that works in stress from one that doesn't (#1895). The maintainer chose to switch to a free spread with full history.

## The claim

At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while Moody's Baa corporate bond yield less the 10-year Treasury yield (`fred/BAA10Y`) is at or below its level 20 daily values (about four weeks) earlier, and hold three-month bills while it is above. Out of the market while credit stress builds, the rule avoids part of the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins always.

## The mechanism

As in the parent. A credit spread rises when the balance sheets of dealers, funds and leveraged traders shrink, and they cut their riskiest positions first. Crypto has no cash flows to anchor its price and is held with high margin, so it depends more than other assets on their risk appetite. A widening of spreads over a month marks a spell in which risk is cut, and such spells last for weeks.

The Baa spread is an investment-grade spread. It widens in the same spells as the high-yield spread, but by less, so a 20-day change in it is noisier. That can make the gate switch more often than the parent's.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4).
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. The contrary view: crypto had little exposure to traditional factors before 2018.
- `crypto-credit-calm`: the parent.

No source tests this exact rule, so the spec sets no `source`.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Signal: hold both coins while `series(fred.BAA10Y) <= lag(series(fred.BAA10Y), month)`, with `month: 20`, as in the parent.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`, so this is trial 2 of the family.

## The result expected, and what refutes it

Expected: a total return a little below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The gate should be shut in much of March 2020 and in the spread's widening in 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. The deflated Sharpe ratio below the harness's level also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean that the weekly check trades too often for its edge.

## The result

**Note, 2026-12-09 (#2297): the verdict is now rejected, not candidate.** The rule's own returns did not change. It reads `BAA10Y`, whose known times were right. But its DSR also reads the returns of its family's other trials. One of them, `crypto-credit-calm`, read FRED's high-yield spread before FRED posted it. With the right times, that trial's Sharpe ratio falls from +0.13 to −0.19. The family's Sharpe ratios are then further apart, so the best of three trials is more likely to be luck. The DSR is 0.909, against 0.970 on the same data with the early times. The level is 0.95. The thesis was refuted before, and still is. The text below is from the run before the change.

The test: `scripts/backtest.py crypto-baa-calm`, on daily prices from 2015-07-28 to 2026-12-03 (4,147 periods), with idle cash at the three-month bill rate and UK tax. ETH-USD joins when it lists. With `BAA10Y`, the spread's history starts long before the coins', so the test covers the crypto falls of 2018, March 2020 and 2022.

**Verdict label: candidate.** The deflated Sharpe ratio of its excess over bills is 0.986 against the level 0.95, over 2 trials (this unit and its parent). It is not a "paper trade": StepM doesn't reject zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is −0.000538 a period.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +47.9% | +57.8% | +55.9% |
| Volatility | 54.5% | 66.5% | |
| Sharpe ratio | +0.95 | +0.99 | +0.98 |
| Max drawdown | −74.8% | −83.8% | −88.7% |

- Costs: 25% of the Sharpe ratio before costs, within Carver's limit of a third. The coins' spreads are estimated from each bar's range (#1175).
- Turnover: 3.1% of the book a period. Mean gross exposure: 58%; time in market: 59%. Capital efficiency: 0.89.
- Beta: 0.54 to the benchmark, 0.44 to the market.
- Factors: the alpha after the Fama–French five factors and momentum is +51% a year (standard error 17%), over the 2,811 periods with factor data. The factors explain 3% of its variance, so this alpha is mostly the coins' own return.
- Crisis windows: it covers the Covid crash, but not LTCM and Russia, nor the financial crisis.

There is no source with a date, so there is no out-of-sample check after a source.

**The thesis didn't hold.** The drawdown is smaller than 1/N's, 75% against 89%, as expected. But the Sharpe ratio, +0.95, is below 1/N's +0.98, which the thesis named as a refutation. The gate cut the volatility by about as much as it cut the return. The "candidate" label says only that the rule's return over bills is unlikely to be luck after two trials, and holding the coins always earns that too. With the full history, the result is the same as the parent's in three years: the credit gate lowers risk, but adds no return for the risk.

## What it had to do without

- **A high-yield spread.** The Baa spread is investment grade. It widens by less than the high-yield spread in the same spells, so its 20-day change can mark a spell of stress later or not at all. Each switch of the gate trades the whole book. This test didn't measure how often the parent's gate would have switched over the same years.
- **Estimated costs.** The coins' spread is estimated from each bar's range (#1175), so the costs can be too high or too low.
- **Survivors.** BTC and ETH are the two coins that lasted. A gate tested on them can't show what it would do for coins that failed.
