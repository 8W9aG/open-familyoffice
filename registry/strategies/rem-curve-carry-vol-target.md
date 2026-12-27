# Mortgage REITs while the yield curve pays their carry, at a volatility target

Draw `draw-1227221544`: an explore draw for a daily strategy in the real estate market. This thesis was written before any test. No strategy held `REM` before this one.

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
