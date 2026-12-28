# Do credit premiums held through funds pay after a hedge? (2026-12-29)

The best portfolio of this search is P18 at 0.75% risk for each source. Its monthly Sharpe ratio is +1.77 from 2018, and the goal is 2.0. The last sources that passed were premiums held through funds (`fund-risk-premiums.md`), because a fund that is held has almost no trading cost. This page tests four more. It was committed before any price of these funds was pulled.

## Markets dropped before a test

The rule on closed-end fund discounts was considered for two more markets. Neither was tested, so neither is a trial.

- **United Kingdom:** a buyer of most shares there pays a stamp duty of 0.5%. The US rule turns each side over 11 times a year, so the duty alone could cost more than the rule earns.
- **Canada:** the search found only monthly net asset values for its split-share funds. The US gaps close within weeks.

## The rules, fixed before the test

| Trial | Members, in equal weights |
| --- | --- |
| R6, securitised credit | SEMMX (Semper), ANGIX (Angel Oak), VCFIX (Voya), JSVIX (Easterly), BDKNX (Braddock), DPFNX (Deer Park) |
| R7, floating-rate loans | FFRHX (Fidelity), EIBLX (Eaton Vance), PRFRX (T. Rowe Price), BKLN (Invesco) |
| R8, long-short credit | BGCIX and BSIIX (BlackRock), JSOSX (JPMorgan), LCMAX (Driehaus) |
| R9, high-yield municipal bonds | VWAHX (Vanguard), NHMRX (Nuveen), AHMAX (American Funds), GHYIX (Goldman Sachs) |

- **The lists come from memory.** A ticker with no history on Yahoo, or whose name there is another kind of fund, is left out and reported. No other fund replaces it.
- **Joining and weights:** a fund joins on its first price. Weights are reset each January and when a fund joins.
- **The hedge:** each month, a regression of the basket's weekly returns over bills on those of SPY and IEF, over the last 104 weeks, gives two hedge ratios. The basket then holds the opposite of each, from the next session. A basket has no position before its first 104 weeks. The hedge is there because the portfolio already carries stock and Treasury risk.
- **Costs:** 2 basis points on each trade of SPY or IEF, and a borrow fee of 0.5% a year on a short of either.
- **Capital:** the basket's size plus the absolute size of both hedges counts to the budget.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.4 or more, a quarterly one of +0.4 or more, and a return above 0 by 2.24 standard errors. The return from 2023 must also be above 0. The bar is 2.24 and not 2 because there are four trials.
- **Portfolio:** P18 at 0.75% with every trial that passes, sized as the other members are. The figure to beat is +1.77.

## Limits known before the test

- **It is not blind.** These funds are known to have fallen hard in March 2020, and loans are known to have done well when bill rates rose.
- **The funds still exist in 2026,** so failed ones are missing.
- **Prices of thinly traded bonds are smoothed.** That hides risk and makes the hedge too small. The quarterly test is there for this reason.
- **Yahoo can miss a payment.** A year with none listed is reported. A correction needs filed returns, as for SHRIX.
