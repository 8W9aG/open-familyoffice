# High-yield bonds unless banks tighten on net and more than before, from 1990

Draw `draw-1211160735`: a revise draw for a quarterly strategy in the bonds market, on `vwehx-lending-standards-level`. This thesis was written before any test.

## What failed in the unit that this revises

`vwehx-lending-standards-level` holds VWEHX while the net tightening of the Fed's survey (FRED `DRTSCILM`) is zero or less, and bills otherwise. Its verdict was `rejected`, with a Sharpe ratio of +0.45 against the fund's +0.59 from 1990 to 2026. It cut the drawdowns of 1990–1992 and 1998–2002, which the change rule of `vwehx-lending-standards` did not. But it stayed out of each recovery while banks still tightened on net after the peak. It earned +5.6% in 1991 against the fund's +27.1%, +1.0% in 2003 against +14.6%, and +0.2% in 2009 against +37.4%. Those missed rebounds cost more than the drawdowns that it saved.

The change rule enters at the peak: the first survey with less tightening than the survey before. So this revision joins the two rules. It holds the fund while banks do not tighten on net, or while their net tightening fell from the survey before. It holds bills only while banks tighten on net and tighten at least as much as before. That is the part of each cycle where both earlier trials agree that credit gets worse.

## The claim

At the start of each quarter, hold VWEHX when the net share of US banks that tighten their standards on commercial and industrial loans to large and middle-market firms is zero or less, or is lower than in the survey before. Hold bills otherwise. Over 1990 to now, this earns a higher Sharpe ratio than VWEHX bought and held, and a higher one than the level rule, because it is back in the fund for each rebound.

## The mechanism

Lown and Morgan (2006) find that the level of net tightening leads business loans and output. While more banks tighten than ease, and more of them than the quarter before, credit to firms that issue high-yield bonds gets tighter at a faster rate. Defaults rise and spreads widen. When the net share starts to fall from its peak, credit still gets tighter, but more slowly, and high-yield prices tend to turn before the survey is back at zero. The level rule paid for that. Holders who stay in high yield through the steepening part of a tightening cycle lose to the rule. The rule in turn gives up the protection of the change rule when banks ease on net but less than before, as in early 2022.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Read in its abstract only, as in the earlier trials (<https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>). Sample end: not stated in the abstract. Published: 2006. #1628 covers it.
- The research report on `DRTSCILM` (`docs/tickers/DRTSCILM.md`, written 2026-12-09, `data_through: 2026-10-01`), which proposed the level. With the write-ups of the three earlier trials, which read the full sample, this idea carries hindsight. So the spec sets `source` with `sample_end: 2026-10-01`, and the `after the source` check cannot judge this trial.
- `hyg-lending-standards`, `vwehx-lending-standards` and `vwehx-lending-standards-level`, the earlier trials of the family.

## What the dependency graph says

Section 4 of the report on `DRTSCILM` says that the latest build of the graph has no usable edge for the series. The thesis uses no edge.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) <= $zero or series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `zero: 0` and `surveys: 1`. Both parameters are those of the earlier trials, not tuned.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Each survey is read as it was public then, with estimated releases before 2010, as in the earlier trials.
- Family: `hyg-lending-standards`. This is the family's fourth trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own and above the level rule's +0.45, with a smaller drawdown than the fund's. The rule holds the fund whenever either earlier rule holds it, so it is in the fund more of the time than either. It should be in for the rebounds of 1991, 2003 and 2009, and should lose with the fund in 2022, as the level rule did.

Refuted:

- if the Sharpe ratio is not above VWEHX bought and held, or if the harness gives a `rejected` verdict;
- if, with the bars from 2007-07 to 2009-12 left out, the rule's Sharpe ratio over bills is not above VWEHX's on the same bars (the test that every earlier trial failed);
- if the rule's return in 1991, 2003 and 2009 together is not above the level rule's in those years.
