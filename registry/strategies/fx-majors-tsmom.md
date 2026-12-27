# Time-series momentum across seven major currency pairs

Draw `draw-1202104519`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** A currency pair that rose over the past year keeps rising, so trend-following across major pairs earns a premium.
- **Rule:** Each week, hold each of seven major FX pairs long if its 12-month return is positive and short if negative, in equal shares.
- **Result:** Sharpe +0.03 against buy and hold's +0.02 from 1997 to 2026, with a drawdown of 27% against 27%; rejected.

## The claim

A currency pair that has risen over the past year tends to keep rising. So each week, hold each of seven major pairs long if its 12-month return is positive and short if negative, in equal shares, earning or paying each pair's interest-rate gap. The book earns a positive return after costs and carry, with little exposure to the dollar as a whole.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in currency forwards as in other assets: under-reaction to news, then over-reaction late in a trend, as investors chase it. Central banks move rates in long cycles, so a currency's trend partly reflects a slow change in its rate gap, which the market prices only gradually. The ones who lose are those who bet on a quick reversal of a long move. Because the rule is applied pair by pair, it works whatever way a pair is quoted: long USDCHF bets on the dollar, long EURUSD on the euro.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, which tests time-series momentum in currencies among other assets.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/currency-momentum.md`: cross-sectional currency momentum earns up to 10% a year before costs, but its gain is concentrated in minor currencies, and the 12-month version earns 1.40% a year after the full quoted spread, with a t-statistic of 0.74. These seven are all majors, so a small result is likely.

## The exact rule

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, each with its quoted spread and its two short rates (#1081, #1198).
- Horizon: weekly.
- Score: `return(price, window)`, the return over the last `window: 252` daily bars. Long when positive, short when negative (`side: sign`), in equal shares, gross 1.
- Benchmark: the default, 1/N of the seven held long.

## The result expected, and what refutes it

Expected: a small positive return after costs and carry, with a Sharpe ratio around 0.2 to 0.4.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py fx-majors-tsmom`, on Yahoo's daily FX from 1996-11-01 to 2026-12-02 (7,820 periods), with each pair's quoted spread and carry, and idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts. The pairs list on Yahoo at different dates, and USDJPY earned no carry for 1,197 periods before the yen rate's data begin.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.359 against the level 0.95. StepM doesn't reject a zero alpha.

| Metric | Strategy, net | 1/N of the seven, from each listing |
| --- | --- | --- |
| A year | −0.8% | +2.2% |
| Volatility | 8.0% | |
| Sharpe ratio | −0.07 | +0.35 |
| Max drawdown | −61.4% | −26.7% |

Mean gross exposure was 96.8%. Costs came to 129.4% of capital, 114% of the Sharpe ratio before costs.

**The thesis did not hold.** Its refutations were a mean return after costs at or below zero, or a DSR under the level, and both apply. Before costs the rule earned a little: costs take more than all of a small positive Sharpe ratio. That fits Menkhoff et al.'s finding that the 12-month version earns little in major currencies after costs.

**The costs are overstated.** The harness still charges FX fills on the stock venue at USD 0.005 a unit of the base currency (#1189), so a weekly rebalance of seven pairs pays far more than an FX broker would charge. #1189 waits on a citable FX commission rate. With costs at their true level the net result would be closer to the small positive figure before costs, but with a Sharpe ratio near zero the verdict would likely stand.

## What it did without

- **An FX cost model.** See #1189.
- **Minor currencies.** Where Menkhoff et al. find most of currency momentum's gain.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its sources are reviewed already.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.15% | +2.11% |
| Sharpe ratio, net | +0.031 | +0.026 |
| Maximum drawdown | -26.5% | -27.0% |
| Costs, of capital | 28.3% | 29.7% |
| Deflated Sharpe ratio | 0.462 | 0.445 |

The verdict does not change.
