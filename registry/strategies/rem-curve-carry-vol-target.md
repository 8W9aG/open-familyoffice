# Mortgage REITs while the yield curve pays their carry, at a volatility target

Draw `draw-1227221544`: an explore draw for a daily strategy in the real estate market. This thesis was written before any test. No strategy held `REM` before this one.

## In brief

- **Claim:** A mortgage REIT is a leveraged carry trade, so it pays only while the yield curve slopes up and volatility is low.
- **Rule:** Each day, hold REM while the 10-year minus three-month spread averaged above zero over 21 days, scaled to 15% volatility, else bills.
- **Result:** Sharpe −0.10 against REM's −0.04 from 2007 to 2026, with a drawdown of 49% against 75%; rejected.

## The claim

A mortgage REIT borrows at short rates and buys long mortgages, so it is a leveraged carry trade on the slope of the yield curve. It earns a premium only while the slope is positive, and it loses most when volatility forces it to sell assets. So hold `REM`, the iShares Mortgage Real Estate ETF, only while the 10-year Treasury yield is above the three-month yield, and hold less of it when its own volatility is high. The rule earns more per unit of risk than `REM` bought and held.

## The mechanism

- **The carry.** A mortgage REIT funds its bonds with short loans, mostly repo, and rolls them over. Its income is about the slope of the curve times its leverage, plus the mortgage spread. When the curve is inverted, that income is near zero or below it, and the fund holds the risk of the trade with little pay for it.
- **The forced sale.** The loans need margin. When mortgage prices swing, lenders ask for more, and the REIT sells into a falling market. The loss is then larger than the fall in its bonds. Volatility stays high for weeks after it rises, so a holder who cuts then avoids part of the sale.
- **Who loses.** Holders who buy mortgage REITs for the dividend yield. They keep the shares when the slope no longer pays for the dividend, and they sell after the dividend is cut.

The first point describes how these firms work. It is general knowledge, and no page in `docs/literature/` tests it.

## The sources

- **Main source:** Koijen, Moskowitz, Pedersen and Vrugt, "Carry", *Journal of Financial Economics* 127(2), 2018 (`docs/literature/carry.md`). Carry, which for a bond is mostly its yield spread over the short rate, predicts returns in each asset class that they study. Their data end in September 2012, and the journal published the paper in 2018. They don't study mortgage REITs. That step is this thesis's own.
- Gârleanu and Pedersen (2011) (`docs/literature/margin-based-asset-pricing.md`): in a funding crisis, an asset that needs margin must pay a higher required return, so its price falls.
- Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`): a portfolio that takes less risk after high volatility has a higher Sharpe ratio. Their weight is one over the variance. This rule uses one over the volatility, capped at 1.

**Related units.** `vwehx-curve-inversion-exit` leaves high-yield bonds for a year after an inversion, as a recession signal. This rule reads the slope of today as income, and comes back as soon as it is positive. `vnq-real-yield` and `vnq-bill-yield-hourly` time equity REITs on changes in a yield. Both were rejected.

**Hindsight.** The author knew before the test that mortgage REITs crashed in 2008 and in March 2020, and that the curve was inverted for most of 2023 and 2024. So this sample isn't a blind test of the volatility target.

## What the dependency graph says

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` name no edge onto `REM`, and `docs/tickers/` has no report on it. The thesis uses no edge.

## The exact rule

- Ticker: `REM`. Benchmark: `REM` bought and held. Horizon: daily.
- **Gate:** hold `REM` when the mean of the last `slope_window: 21` daily values of FRED's `T10Y3M`, as known then, is above `zero: 0`. Otherwise hold three-month bills. The mean of a month stops one odd value from moving the book. `vwehx-curve-inversion-exit` found one such value, on Good Friday 2017.
- **Size:** scale the holding down to `target_vol: 0.15` a year on the volatility of its last `vol_window: 21` daily changes, and never above 1. The rest is in bills.
- **Buffer:** keep the holding while its target is within `buffer: 0.25` of it, relative to its size, to limit the cost.

The values are round ones, set before the test and not searched. 21 bars is one month, close to Moreira and Muir's 22 days.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `REM`'s and a drawdown less than half of its. `REM` starts in May 2007, in the inversion of that year, so the rule starts in bills. It then holds little in late 2008 and after the first days of March 2020.

Refuted if the net Sharpe ratio is at or below `REM`'s, or if the harness rejects the unit. The gate alone is refuted if `REM` earned more than bills over the inverted spans. The hard cases are 2023 and 2024, when the slope was negative and mortgage REITs could still gain, and the rebounds of 2009 and late 2020, when volatility was high and the rule held little.

## The result

The harness ran the spec once (one trial) on `REM`'s daily bars from 2007-06-07 to 2026-12-24. The figures are net of costs and before UK tax, with dividends net of the tax withheld at source and idle cash in three-month bills.

| | Rule, net | REM bought and held |
|---|---|---|
| Return a year | −0.6% | −3.7% |
| Volatility | 13.1% | 28.4% |
| Sharpe ratio | −0.10 | −0.04 |
| Largest drawdown | 49% | 75% |

The verdict is **rejected**, and the thesis didn't hold. The deflated Sharpe ratio is 0.33 against the level 0.95. The rule lost less than `REM`, but only because it held less of it: its mean gross exposure is 65%. Against `REM` held at the same exposure, its mean excess is −0.002% a day. The alpha on the Carhart factors is −4.4% a year (standard error 2.4%).

**After the source.** The split is at the end of the source's sample, 2012-09-30. The rule's Sharpe ratio is −0.20 before it and +0.11 after it, against −0.18 and +0.09 for `REM`. The mean excess over `REM` after the date is −0.005% a day, so the check fails.

**The carry didn't pay while the curve sloped up.** These figures come from the record's daily series, after the test. They are a diagnosis and not a new rule. On the days that the rule held `REM`, `REM` itself earned about 0.7% a year less than bills. On the other days it earned about 4.6% a year less than bills. So the gate has the sign that the thesis gives, but the premium that the rule needs isn't there. The gate with no size rule and no cost would have a Sharpe ratio of about −0.02.

| Span in bills | Trading days | REM | Bills |
|---|---|---|---|
| 2019-06-05 to 2019-10-30 | 104 | +5.5% | +0.8% |
| 2020-02-27 to 2020-03-09 | 8 | −14.0% | +0.0% |
| 2022-11-11 to 2025-01-02 | 537 | +4.0% | +11.4% |
| 2025-03-19 to 2025-05-12 | 38 | −7.1% | +0.6% |
| 2025-06-27 to 2025-09-22 | 60 | +4.3% | +1.0% |

Three shorter spans, of 3 to 8 days, are left out of the table.

- **The largest losses came with a positive slope.** The rule lost 25.8% in 2007, 23.6% in 2008 and 27.2% in 2022. The curve sloped up in most of those days. In 2022 the 21-day mean stayed above zero until November, while rates rose fast and mortgage prices fell. The slope measures the income of the trade, and not the risk to its capital.
- **The size rule helped in one crash.** In 2020 the rule made 6.5% and `REM` lost 21.9%. In 2007 the size rule didn't help: the fall was slow at first, and the rule held up to 84% in `REM` into it.
- **The cost.** Costs summed to 10.7% of capital, and took 70% of the Sharpe ratio before costs, measured with no bill rate taken off.

## What the unit had to do without

- **A quoted spread.** `REM` has no quoted spread in the registry, so the harness charged its estimate from daily ranges, which is mostly the bar's volatility. A lower cost wouldn't change the verdict, because with no cost at all the rule still earned less than bills on its holdings.
- **The mortgage spread.** A mortgage REIT earns the mortgage yield over its funding cost. The Treasury slope leaves out the mortgage spread, and the hedges that these firms hold.
- **Few inversions.** `REM` starts in 2007, so the gate closed for more than 100 days only twice.
- **Dividends in the volatility.** The size rule reads the changes of the close, which falls on each ex-date. `REM` pays about 2% to 5% of its price each quarter, so the rule holds a little less for a month after each payment.

`REM`'s stored dividends have no missing quarter from 2008 to 2026, so its low return isn't an error in the data.

## Datasets that would help

`wanted` in the spec names the rate on agency mortgage bonds and `REM`'s quoted spread.

## Literature

The three papers cited have pages in `docs/literature/` already, so no issue was opened.
