# High-yield bonds while banks do not tighten on net, from 1990

Draw `draw-1210235313`: a revise draw for a quarterly strategy in the bonds market, on `vwehx-lending-standards`. This thesis was written before any test.

## What failed in the unit that this revises

`vwehx-lending-standards` holds VWEHX when the net tightening of the Fed's survey (FRED `DRTSCILM`) is lower than in the survey before, and bills otherwise. Its verdict was `paper trade`, with a Sharpe ratio of +0.94 against the fund's +0.67 from 1990 to 2026. But its thesis set one more test, and that test failed: with the bars from 2007-07 to 2009-12 left out, its Sharpe ratio was equal to the fund's (+0.74 against +0.74). It cut the drawdown deeply in 2008, 2020 and 2022, but hardly at all in 1990–1992 (−4.2% against −4.2%) and 1998–2002 (−9.3% against −10.7%).

The rule reads the change in tightening. A change is noisy: the series moves by 11.6 points a quarter, and it can fall for one quarter while most banks still tighten. So in a long tightening, such as 1998 to 2002, the rule went in and out of the fund. This revision reads the level in place of the change. It holds the fund only while banks, on net, do not tighten at all.

## The claim

At the start of each quarter, hold VWEHX when the net share of US banks that tighten their standards on commercial and industrial loans to large and middle-market firms is zero or less. Hold bills otherwise. Over 1990 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown. Unlike the first two trials, its edge also shows outside 2007–2009.

## The mechanism

Lown and Morgan (2006) put the level of net tightening, not its change, in their model of loans and output. They find that the level leads business loans and real output. Firms that issue high-yield bonds depend on credit that they can refinance. While more banks tighten than ease, credit to those firms gets tighter each quarter, even when fewer banks tighten than before. So defaults rise and spreads stay wide until the net share is back at zero. The holders of high-yield bonds who stay in through a tightening cycle lose to the rule. The cost of the rule is that it stays out of the first part of each recovery, while banks still tighten on net and high-yield prices already rise. The rule is a bet that the losses that it misses are larger than the gains that it misses.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Read in its abstract only, as in the earlier trials (<https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>). Sample end: not stated in the abstract. Published: 2006. It is about loans and output, not bond returns. #1628 covers it.
- The research report on `DRTSCILM` (`docs/tickers/DRTSCILM.md`, written 2026-12-09, `data_through: 2026-10-01`). Its section 8 proposes the level, not the change, to time equities. This thesis takes that idea to high yield, after the write-up of `vwehx-lending-standards` read the full sample. So the idea carries hindsight, and the main source for the split is the report: the spec sets `source` with `sample_end: 2026-10-01`. Almost no span is after it, so the `after the source` check cannot judge this trial.
- `vwehx-lending-standards` and `hyg-lending-standards`, the two earlier trials of the family.

## What the dependency graph says

Section 4 of the report on `DRTSCILM` says that the latest build of the graph has no usable edge for the series. The thesis uses no edge.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) <= $zero`, with `zero: 0`. Zero is the line between net tightening and net easing, and is not tuned. A survey with exactly 0.0 means that as many banks eased as tightened, so the rule holds the fund.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Each survey is read as it was public then, with estimated releases before 2010, as in the earlier trials.
- Family: `hyg-lending-standards`. This is the family's third trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own, with a smaller drawdown, from 1990 to now. The rule should be out of the fund from 1990 into 1992, from late 1998 into 2003, from late 2007 into 2010, from mid-2020 into 2021, and from late 2022 into 2024. It should miss part of each rebound, such as 2009.

Refuted:

- if the Sharpe ratio is not above VWEHX bought and held, or if the harness gives a `rejected` verdict;
- if, with the bars from 2007-07 to 2009-12 left out, the rule's Sharpe ratio over bills is not above VWEHX's on the same bars (the test that the first two trials failed);
- if the rule's drawdown from 1998 to 2002 is not at most two thirds of the fund's.
