# High-yield mutual fund scaled to a constant volatility

Draw `draw-1210142231`: an explore draw for a monthly strategy in the bonds market. Its first suggested ticker is VWEHX. This thesis was written before any test.

## In brief

- **Claim:** Scaling a high-yield fund to a constant volatility raises its Sharpe ratio, as Harvey et al. (2018) report for credit.
- **Rule:** Each month, hold VWEHX at the lesser of 1 and 5% over its 63-day volatility, with the rest in bills.
- **Result:** Sharpe +0.31 against VWEHX's +0.34 from 1980 to 2026, with a drawdown of 27% against 31%, and a DSR of 0.9499 with price impact (#3492); rejected.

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

## The result

**Candidate.** This is the harness's label, but the thesis did not hold. `scripts/backtest.py vwehx-vol-target` ran the spec on 1980-05-02 to 2026-12-08, 11,745 daily periods, net of costs and before UK tax. It is the first trial of its family.

| Metric | Strategy, net | VWEHX bought and held |
| --- | --- | --- |
| A year | +5.8% | +6.3% |
| Volatility | 4.4% | 5.4% |
| Sharpe ratio | +0.38 | +0.41 |
| Max drawdown | -26.9% | -31.4% |

- The deflated Sharpe ratio is 0.995 over 1 trial, above the level of 0.95. This tests the Sharpe ratio against zero, not against VWEHX's.
- Two checks fail, so the verdict isn't "paper trade". StepM doesn't reject zero alpha, and the mean excess over VWEHX is -0.000017 a period.
- The mean gross exposure is 0.94. Costs are 6% of the Sharpe ratio before costs, and the turnover is low, so costs did not cause the loss.

**After the source.** The edge did not hold after 2018-12-31. In the 1,995 periods after it, the record gives a Sharpe ratio of +0.67 against VWEHX's +0.78, with a mean excess of -0.004% a period. Before it, the record gives +1.44 against +1.25. These split figures don't subtract the bill rate, so they are higher than those in the table.

## Where it lost

I computed these figures from the recorded returns after the test. They chose nothing in the rule. Each Sharpe ratio is over bills.

| Span | Strategy | VWEHX |
| --- | --- | --- |
| 1980 to 1986 | +0.39 | +0.31 |
| 1987 to 1992 | +0.04 | +0.05 |
| 1993 to 1999 | +0.82 | +0.82 |
| 2000 to 2006 | +0.22 | +0.28 |
| 2007 to 2009 | -0.40 | +0.10 |
| 2010 to 2019 | +1.39 | +1.42 |
| 2020 | -0.43 | +0.43 |
| 2021 and 2022 | -0.88 | -0.81 |
| 2023 to 2026 | +0.25 | +0.29 |

- **It scales down too late and stays down too long.** Both drawdowns run from 2007-05-31. The strategy's trough was 2008-11-24, and the fund's was 2008-12-05. So the rule took most of the fall at full or near-full size. Then the 63-day volatility stayed high into 2009 and kept the rule small in the rebound. The same happened in 2020: the fall in March came in days, and the rebound came while the volatility was still high.
- **In calm years it is nearly the fund.** From 1993 to 1999 and from 2010 to 2019, its Sharpe ratio is within 0.03 of the fund's, so it held most or all of the fund.
- **The smaller drawdown has a cost.** The drawdown fell from 31% to 27%, but the Sharpe ratio fell too. This is the bonds result of Harvey et al., a smaller tail with no gain, not their credit result.

## Did the thesis hold?

No. The net Sharpe ratio, +0.38, is below VWEHX's +0.41, which the thesis named as its refutation. The drawdown is smaller, as expected, but by less than expected. The harness's label is "candidate" because the Sharpe ratio is above zero after deflation, not because the rule beat the fund.

A high-yield fund's volatility rises in a crash, and its return is highest just after the crash. A rule that scales down only when the trailing volatility has risen sells at the low and buys back after the rebound. The leverage effect that Harvey et al. use needs the volatility to rise before most of the loss. In VWEHX's falls of 2008 and 2020, the rule lost more than the fund over each span, which fits a volatility that caught up after the loss.

## What it had to do without

- **Leverage.** Harvey et al. scale up in calm spells as well as down in turbulent ones. The interpreter never scales up, so this rule holds the whole fund in calm spells and gets only the down side of the scaling. A target above the calm volatility with leverage could differ.
- **An exponential weighting.** Harvey et al. use an exponentially weighted volatility with a half-life of 20 to 90 days. The grammar's `volatility` weights the 63 days equally, so a shock leaves the window all at once.
- **Daily prices before about 1986.** The data-quality check finds many large moves at month ends from 1980 to 1985. Yahoo's early VWEHX prices seem to move mostly once a month, so the volatility read in those years is not a daily volatility.
- **Credit numbers from the source.** The review of Harvey et al. states the credit result in words only, so the size of the gain expected for credit is not known.

## Literature

Each source that the thesis cites has a page in `docs/literature/`, so no literature issue was opened.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills stays +0.31, and the deflated Sharpe ratio goes from 0.9507 to 0.9499, under the level of 0.95. This fund reports no volume, so its own fills pay nothing. The DSR falls because the returns of its family's other trials changed. The text above gives the record before price impact.
