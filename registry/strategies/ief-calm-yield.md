# Intermediate Treasuries while the ten-year yield is calm

## In brief

- **Claim:** Intermediate Treasuries earn more for their risk while the ten-year yield is calm than after it has been turbulent.
- **Rule:** Each month, hold IEF while the 63-day spread of the ten-year yield's daily changes is below its one-year mean, else bills.
- **Result:** Sharpe +0.24 against IEF's +0.21 from 2002 to 2026, with a drawdown of 10% against 25%; rejected.

## The claim

IEF (the 7–10 year Treasury ETF) earns more for its risk in the months when the ten-year yield has moved little than in the months after it has moved a lot. So holding IEF only while the yield is calm, and bills otherwise, has a higher Sharpe ratio than IEF bought and held.

## The mechanism

The size of the ten-year yield's daily change persists: the report on `DGS10` gives an autocorrelation of 0.278 at lag 1 and 0.241 at lag 21 for the absolute change, against 0.063 and −0.005 for the signed change. So a turbulent month tends to be followed by another turbulent month, while its direction is not known. If the expected return of duration does not rise with that turbulence, a holder earns the same premium with more risk in turbulent months. Stepping out to bills then gives up little return and removes much of the risk. Who loses: holders who must keep duration through rate shocks, such as index funds and liability-matching investors, and who bear the extra risk without extra pay.

There is a reason to expect the opposite. Harvey et al. (2018, `docs/literature/impact-of-volatility-targeting.md`) find that volatility scaling raises the Sharpe ratio of equities and credit, through the leverage effect, but not of bonds. For US 10-year bonds from 1963 to 2017 it fell from 0.25 to 0.06, and for 10-year Treasury futures from 1988 to 2017 it stayed at 0.64 against 0.63. The same `DGS10` report also notes that the yield fell, on average, in the most turbulent market condition, which is a gain for holders. A flight to quality makes the yield turbulent and pays bonds at the same time. This test asks whether a gate on the yield's own turbulence, not a continuous scaling, does better since 2002.

## The sources

- **The main source:** the quarterly report on `DGS10`, `docs/tickers/DGS10.md`, section 4 and its idea "Hold duration only when the yield is calm". Its `data_through` is 2026-12-10, and it was written on 2026-12-12. The report read the whole history, so this idea carries hindsight. It is a trial in its own family, and the spec sets `source` with `sample_end: 2026-12-10`. No span after the source is left, so the backtest has no out-of-sample part.
- **The prior against it:** Harvey et al. (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1), reviewed in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017. It was published in the fall of 2018.

## What the dependency graph says

There is no ticker report for IEF. The `DGS10` report says that the latest build of the graph has no usable edge for `DGS10`. The build as of 2020-01-01 suggests one edge from it, to `CL`, which this rule does not use. None of the draw's suggested edges ends on IEF. The rule reads only the yield's own history and uses no edge, so the spec names none.

## The exact rule

- **Universe:** IEF.
- **Signal:** the standard deviation of the last 63 daily changes of FRED's `DGS10` (about three months), each value read as it was public then. The grammar's `volatility` reads the ratio of each level to the one before. For a yield this would be the change relative to the yield's level, which is large when the yield is near zero. So the rule reads `volatility(exp(DGS10))`: the ratio of exp(y_t) to exp(y_{t−1}) is exp(Δy), and exp(Δy) − 1 is close to Δy for the daily changes of a few basis points. Its standard deviation is close to that of the change in points of yield. It overstates the largest days slightly: a change of 0.75 points gives 1.12.
- **Gate:** hold IEF while that standard deviation is below its own mean over the last 252 values (about one year). Else hold three-month Treasury bills. The 63 and the 252 come from the report's idea and the convention of a one-year mean. They are fixed before the test and are not searched.
- **Rebalance:** monthly, at the harness's monthly bar.
- **Benchmark:** IEF bought and held.

## The result expected, and what refutes it

Expected: the rule is out of IEF in parts of 2008, 2013 (the taper), March 2020 and 2022, and so has a smaller largest loss than IEF. Its Sharpe ratio is above IEF's, but by a small margin, because the flights to quality in 2008 and 2020 paid bonds in turbulent months.

Refuted if the net Sharpe ratio is not above IEF's over the same span, or if the rule fails the deflated Sharpe ratio. With Harvey et al.'s result for bonds, a refutation is the more likely outcome.

## The test

`uv run python scripts/backtest.py ief-calm-yield` ran the spec once, from 2002-08-02 to 2026-12-11 (6,130 daily periods), after costs and before UK tax. It is the family's first trial. The record is `backtests/ief-calm-yield.json`.

## The result

The verdict is **rejected**.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +2.8% | +3.0% |
| Volatility | 4.5% | 6.8% |
| Sharpe ratio | +0.23 | +0.20 |
| Largest loss | −10.3% | −24.5% |

- The rule held IEF 57% of the time and made 22 trades. Costs took 5% of its Sharpe ratio before costs.
- The deflated Sharpe ratio is 0.873, under the level of 0.95, over 1 trial. StepM does not reject a zero alpha. The mean excess over IEF after costs and tax is −0.000028 a period, so the check of excess after costs fails.
- On the days that it held IEF, it earned slightly less than IEF on all days (in-market Sharpe 0.0207 against 0.0220 a day). Its in-market return is at the 69th percentile of random entries with the same exposure (p = 0.31). So the gate does not choose better months. It only holds less duration.
- **After the source:** the source's sample ends on 2026-12-10, one day before the backtest ends, so there is no span after it to judge.

**Did the thesis hold?** Partly, and not enough. The Sharpe ratio is above IEF's, as expected, and the largest loss is less than half of IEF's, because the rule was out of IEF for much of 2022. But the gain in the Sharpe ratio is small, and the deflated Sharpe ratio fails, which the thesis named as a refutation. So the thesis is refuted. The result agrees with Harvey et al. (2018): for bonds, a gate on past turbulence cuts the risk about as much as it cuts the return. The flights to quality of 2008 and 2020 made the yield turbulent while they paid bonds.

## What the unit had to do without

- **A measure of the change in points of yield.** The grammar's `volatility` reads ratios of levels, and has no operator for the spread of differences. The rule reads `volatility(exp(DGS10))`, which is close to the spread of the change in points for daily changes of a few basis points, and overstates the largest days slightly.
- **The market's own forecast of bond turbulence.** The MOVE index of Treasury option volatility would let the rule step out before a shock, not after it. It is recorded under `wanted`.
- **A longer sample.** IEF starts in 2002, so the test sees two flights to quality (2008, 2020) and two rate shocks (2013, 2022). `DGS10` goes back to 1962, but no registered fund holds duration before 2002.

## Literature

No new issue is opened. The thesis cites the `DGS10` ticker report and Harvey et al. (2018), which `docs/literature/impact-of-volatility-targeting.md` already reviews.
