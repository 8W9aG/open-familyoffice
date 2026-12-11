# High-yield bonds while banks ease their lending standards

Draw `draw-1203090846`: an explore draw for a quarterly strategy in the bonds market. The draw suggested AGG, HYG, IEF and TLT, with Yahoo Finance prices. This thesis was written before any test.

## In brief

- **Claim:** Banks that tighten their lending standards less than before mark a better time to hold high-yield bonds.
- **Rule:** Each quarter, hold HYG while the Fed survey's net tightening of business-loan standards fell, else bills.
- **Result:** Sharpe +0.58 against HYG's +0.26 from 2007 to 2026, with a drawdown of 10% against 35%; rejected.

## The claim

At the start of each quarter, hold HYG, the iShares high-yield corporate bond fund, when the net share of US banks that tighten their lending standards on commercial and industrial loans to large and middle-market firms is lower than in the survey before. Hold bills otherwise. Banks that ease, or tighten less than before, mark a credit cycle that is getting better: defaults fall and credit spreads narrow over the next quarters. So the rule earns more per unit of risk than holding HYG, and it is out of HYG in the quarters when credit gets harder to find.

## The mechanism

The Federal Reserve's Senior Loan Officer Opinion Survey asks banks each quarter whether they tightened or eased their standards for business loans. FRED's `DRTSCILM` is the net percentage that tightened. Lown and Morgan (2006) find that shocks to these lending standards go with changes in banks' business loans and in real output, and that standards explain loans and output far better than loan rates do. When banks tighten, firms that depend on bank credit find it harder to refinance. Firms that issue high-yield bonds are such firms. So their defaults rise and their bonds' spreads widen, and HYG loses. When the tightening falls, the reverse happens.

The survey is published some weeks after the quarter that it covers, and bond prices may already show some of the change by then. The thesis is that they do not show all of it: the survey is a slow, public signal that bond investors underweight. The investors who lose to the rule are holders of high-yield bonds who stay in through a tightening cycle, because they look at the spread they earn now and not at the credit that their issuers will be able to get.

This rule reads the change in the survey, not its level. The level is high just after a crisis, when spreads are wide and high-yield bonds are cheap. So a rule on the level would be out at the wrong time. The change turns down as soon as banks stop tightening more, which is near the bottom of the cycle.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Read in its abstract on IDEAS/RePEc, <https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>; the full text is behind a paywall. The abstract says: "shocks to lending standards are significantly correlated with innovations in commercial loans at banks and in real output", and "Credit standards strongly dominate loan rates in explaining variation in business loans and output." Sample end: not stated in the abstract, so none is given. Published: the September 2006 issue. The `source` field gives the year, 2006, because no day is stated. The paper is about loans and output, not bond returns. The step from its result to high-yield bonds is this thesis's own.
- `hyg-credit-spread-value`: an earlier quarterly rule on HYG that holds it when the high-yield spread is wide, the opposite side of the credit cycle from this rule.

## The exact rule

- Ticker: HYG. Benchmark: HYG bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`. So the newest survey that is public at the bar shows less net tightening than the survey before it.
- When the signal holds, hold HYG with the whole book. Else hold bills.
- Each survey is read as it was public then, from FRED's vintages.
- The one-survey change was chosen before the test, as the shortest change that the survey gives. It was not tuned. This is the family's only trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above HYG's own, with a smaller drawdown, from 2007 (HYG's first year) to now. The rule should be out of HYG through most of 2007–2008 and 2022–2023, when banks tightened more each quarter, and in HYG through the easing of 2010–2014.

Refuted: if the Sharpe ratio is not above HYG bought and held, or if the excess over HYG after the paper's publication is not above 0. A `rejected` verdict from the harness also refutes it.

## The test

`uv run python scripts/backtest.py hyg-lending-standards`, on 2026-12-03. It ran on daily bars from 2007-07-03 to 2026-12-02 (4,886 bars), as the first trial of a new family. The rule acts once a quarter. The survey needed a new untradable ticker, `DRTSCILM`, so that the strategy could read it.

## The result

**Verdict: `paper trade`.** The deflated Sharpe ratio is 0.995 over 1 trial, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over HYG after costs and tax is above 0 (+0.0039% a bar). Every gating check passed.

| | The rule, net | HYG bought and held |
| --- | --- | --- |
| Return a year | +4.9% | +3.8% |
| Volatility | 5.9% | 10.8% |
| Sharpe ratio | +0.58 | +0.26 |
| Max drawdown | −10.3% | −35.2% |

The rule was in HYG for 50% of the time (39 of 78 quarters), with a beta of 0.30 to HYG, and it switched 28 times. Its costs took 5% of its Sharpe ratio before costs. It was out of HYG from 2007Q4 to 2009Q1, in from 2009Q2 to 2011, and out from 2022Q1 to 2023Q4, as the thesis expected. It was also out in 2020Q1, the Covid crash, and in for most of 2017–2018 and 2021.

**Most of the edge is from 2008.** Over the bars from 2010 on, the rule's Sharpe ratio over bills and HYG's are both +0.35 (my own computation from the record's series, not a harness check). So after the financial crisis, the rule earned the same return per unit of risk as HYG with half the exposure, and its excess return came from missing the losses of 2007–2008. One cycle carries the excess. The deflated Sharpe ratio counts one trial, but it can't count how few independent credit cycles the sample holds: about three (2008, 2020 and 2022).

**After the source.** The split is at the paper's publication, 2006 (read as 2006-12-31), before HYG's first bar. So every bar is after the source: Sharpe ratio +0.84 against HYG's +0.40 on the harness's split scale, with a mean excess of +0.003% a bar, above 0. The check says nothing more than the full-period result.

**Did the thesis hold?** Its tests of refutation pass: the Sharpe ratio is above HYG's, the drawdown is less than a third of HYG's, the excess after the publication is above 0, and the verdict is not `rejected`. But the claim that the rule "earns more per unit of risk" held only over the full sample, which includes 2008. From 2010 on, it held HYG's Sharpe ratio, not a higher one. What held throughout is the smaller drawdown: the rule was out of HYG in each of the three sell-offs of credit.

## What it had to do without

- **The paper's full text.** It is behind a paywall, so only its abstract was read, and its sample end is not known. The paper is about bank loans and output, not bond returns. The link to high-yield bonds is this thesis's own.
- **A long sample.** HYG starts in 2007, so the test has 78 quarterly decisions and about three credit cycles. The survey goes back to 1990 in its current form, but no tradable high-yield fund does.
- **The other questions of the survey.** The survey also asks about demand for loans and the spreads banks charge. This rule reads only the net tightening for large and middle-market firms.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- The ICE BofA US High Yield Index's total-return history from 1986. FRED now shows only its last three years, so the full history is paid. It would test the rule over 1990–1991 and 2001–2002 as well, and so over more than three credit cycles.

## Literature

Lown and Morgan (2006) is not in `docs/literature/` and no open issue covers it, so a literature issue was opened for it: #1628.

## Note, 2026-12-03

The family has a second trial, `vwehx-lending-standards`: the same rule on the Vanguard High-Yield Corporate Fund from 1990. This record now counts 2 trials. Its deflated Sharpe ratio is 0.964, still above 0.95, so the verdict is still `paper trade`. Over 1990–2026, the revision found the same as this unit: outside 2007–2009, the rule's Sharpe ratio equals the fund's.

## Note, 2026-12-10

The family has a third trial, `vwehx-lending-standards-level` (`draw-1210235313`), which reads the level of net tightening in place of its change. This record now counts 3 trials. Its deflated Sharpe ratio falls from 0.964 to 0.907, under the level of 0.95, so the verdict changed from `paper trade` to `rejected`. The rule and the data are unchanged: its Sharpe ratio is still +0.58 against HYG's +0.26.
