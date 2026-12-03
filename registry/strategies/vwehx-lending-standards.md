# High-yield bonds while banks ease their lending standards, from 1990

Draw `draw-1203224943`: a revise draw for a quarterly strategy in the bonds market, on `hyg-lending-standards`. This thesis was written before any test.

## What failed in the unit that this revises

`hyg-lending-standards` holds HYG when the Federal Reserve's survey shows less net tightening of business-loan standards than the survey before, and bills otherwise. Its verdict was `paper trade`, but its write-up found that most of its edge is from 2008. From 2010 on, its Sharpe ratio over bills and HYG's were the same, +0.35. HYG starts in 2007, so its test held about three credit cycles (2008, 2020 and 2022), and one of them carried the excess. Its write-up asked for a high-yield total return from before 2007, to test the rule over the 1990–1991 and 2001–2002 cycles too.

This revision addresses that. It keeps the rule exactly, and trades a high-yield fund with a much longer history: the Vanguard High-Yield Corporate Fund (VWEHX), whose daily prices, with distributions, start in 1980 on Yahoo Finance. The survey in its current form starts in 1990Q2. So the test runs from 1990 and holds five credit cycles: 1990–1991, 2001–2002, 2008, 2020 and 2022. The question is whether the rule's edge is a property of the credit cycle, or of 2008 alone.

## The claim

At the start of each quarter, hold VWEHX when the net share of US banks that tighten their standards on commercial and industrial loans to large and middle-market firms is lower than in the survey before. Hold bills otherwise. Over 1990 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown, and its edge does not come from one cycle.

## The mechanism

The same as `hyg-lending-standards`. The Senior Loan Officer Opinion Survey (FRED `DRTSCILM`) gives the net percentage of banks that tightened their standards for business loans. Lown and Morgan (2006) find that shocks to these standards go with changes in business loans and in real output. Firms that issue high-yield bonds depend on credit that they can refinance. When banks tighten more, those firms' defaults rise and their bonds' spreads widen. When the tightening falls, the reverse happens. The survey is published some weeks after the quarter it covers. The thesis is that high-yield prices do not show all of its news by then. The holders of high-yield bonds who stay in through a tightening cycle lose to the rule.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. As in `hyg-lending-standards`, it was read in its abstract only (<https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>). Sample end: not stated in the abstract, so none is given. Published: the September 2006 issue, given as the year 2006. It is about loans and output, not bond returns. The step to high-yield bonds is this thesis's own. A literature issue already covers it: #1628.
- `hyg-lending-standards`, the unit that this revises.

With the split at 2006, this test has 16 years before the source and 20 after it. So unlike the first trial, this one has a span before the publication to compare.

## The exact rule

- Ticker: VWEHX, the Vanguard High-Yield Corporate Fund's Investor Shares. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`, as in `hyg-lending-standards`. Not changed, not tuned.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Each survey is read as it was public then. ALFRED's vintages of `DRTSCILM` start on 2010-04-20. Each survey from before then counts from its estimated first release: its own date plus the series' median lag from 2010 on (`open_familyoffice/vintages.py`, #1102).
- Family: `hyg-lending-standards`. This is the family's second trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own, with a smaller drawdown, from 1990 to now. The rule should be out of VWEHX through most of 1990, 2000–2001, 2007–2008 and 2022–2023, and in through the easing of 1992–1997, 2003–2006 and 2010–2014.

Refuted: if the Sharpe ratio is not above VWEHX bought and held, if the excess over VWEHX after the publication is not above 0, or if the harness gives a `rejected` verdict. And the claim that the edge is not from one cycle is refuted if the rule's Sharpe ratio, with the 2007–2009 bars left out, is not above VWEHX's on the same bars.
