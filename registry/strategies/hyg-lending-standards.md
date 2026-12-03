# High-yield bonds while banks ease their lending standards

Draw `draw-1203090846`: an explore draw for a quarterly strategy in the bonds market. The draw suggested AGG, HYG, IEF and TLT, with Yahoo Finance prices. This thesis was written before any test.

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
