# High-yield mutual fund scaled to a constant volatility

Draw `draw-1210142231`: an explore draw for a monthly strategy in the bonds market. Its first suggested ticker is VWEHX. This thesis was written before any test.

## The claim

Volatility targeting raises the Sharpe ratio of credit, as Harvey et al. (2018) report for risk assets. VWEHX (the Vanguard High-Yield Corporate Fund), held each month at the lesser of 1 and a 5% annual target over its trailing 63-day volatility, with the rest in three-month bills, earns a higher net Sharpe ratio than VWEHX bought and held, and has a smaller maximum drawdown.

## The mechanism

High-yield bonds are a risk asset. Their volatility rises after losses and persists (the leverage effect). Volatility rises more than the expected return in those spells, so the return for each unit of risk is lowest in them. A rule that holds less of the fund after volatility has risen gives up little return, and takes much less risk. Harvey et al. find that this works like momentum: the position falls after losses.

High-yield prices also adjust slowly, because the bonds trade seldom. So a fund's net asset value keeps falling for some time after a shock, and a rule that cuts its position after the first weeks of a shock misses part of the rest. The side that loses is a holder of high-yield credit who keeps the whole position through a crisis and sells late, or a holder who must sell then to meet redemptions.

## The sources

- **Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018)**, "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). Reviewed in `docs/literature/impact-of-volatility-targeting.md`. Volatility scaling raises the Sharpe ratio of equities and credit, but not of bonds, currencies or commodities. In all of them it cuts the left tail. Their samples end in 2017. The review gives no exact last day, so the spec gives `published: 2018` and no `sample_end`. The page states credit's result in words only. It gives no credit numbers, so the credit gain is the paper's claim, not a number that I checked.
- **Moreira and Muir (2017)** (`docs/literature/volatility-managed-portfolios.md`) and **Cederburg et al. (2020)** (`docs/literature/volatility-managed-portfolios-reply.md`), which find that the gain of volatility management mostly fails in real time. They are the reason to expect a small effect, or none.

## What it changes from the units before it

- `vwehx-200-day-trend` (a candidate) holds VWEHX or bills on its own trend. This unit has no on and off signal. It holds VWEHX at all times, and only the size of the position changes.
- `bito-vol-managed` and the `crypto-vol-managed` units use the same sizing on crypto. No unit in the registry targets volatility on a bond.

## What the dependency graph says

No ticker report exists for VWEHX in `docs/tickers/`. The rule reads only VWEHX's own prices, and it uses no edge of the graph (build of 2026-12-08). The spec names none.

## The exact rule

- **Ticker:** VWEHX, with dividends reinvested. **Horizon:** monthly.
- **Size:** at the start of each month, hold VWEHX at min(1, 0.05 / σ), where σ is the annualised volatility of its last 63 daily returns. Hold the rest in three-month Treasury bills. The interpreter's `target_volatility` scales down and never up, so the rule never borrows.
- **Parameters:** `window: 63` (about three months; the review advises a slow window of 60 to 90 days so that turnover stays low). `target_vol: 0.05`. Both are fixed before the test, and no other value is tried.
- **Benchmark:** VWEHX bought and held.

The 5% target carries hindsight. Before I chose it, I read in `vwehx-200-day-trend` that VWEHX's volatility over its whole history was 5.3%. Harvey et al. set their constant on the whole sample so that the realised volatility meets the target. This target does the same in one step. It is a look-ahead in the level of risk, not in its timing.

## The result expected, and what refutes it

Expected: a net Sharpe ratio a little above VWEHX's (Harvey et al. report gains of about 0.1 for risk assets), a maximum drawdown well below VWEHX's, and a lower annual return, because the rule holds bills part of the time.

Refuted if the net Sharpe ratio is at or below VWEHX's, or if the harness's checks reject the unit. A smaller drawdown with no gain in the Sharpe ratio is the result that Harvey et al. report for bonds, not for credit. It would refute the claim of a gain for credit, and it would agree only with the claim of a smaller tail.
