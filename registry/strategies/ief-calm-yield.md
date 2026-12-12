# Intermediate Treasuries while the ten-year yield is calm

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
