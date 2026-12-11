# High-yield bonds while banks do not tighten on net, from 1990

Draw `draw-1210235313`: a revise draw for a quarterly strategy in the bonds market, on `vwehx-lending-standards`. This thesis was written before any test.

## In brief

- **Claim:** Banks that do not tighten their business-loan standards on net mark a better time to hold high-yield bonds, over five credit cycles.
- **Rule:** Each quarter, hold VWEHX while the Fed survey's net tightening is zero or less, else bills.
- **Result:** Sharpe +0.45 against VWEHX's +0.59 from 1990 to 2026, with a drawdown of 15% against 31%; rejected.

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

## The test

`uv run python scripts/backtest.py vwehx-lending-standards-level --family`, on 2026-12-10. It ran on daily bars from 1990-07-03 to 2026-12-08 (9,175 bars), as the third trial of the family `hyg-lending-standards`, and reran the other two members. The rule needs one survey, so its first decision is 1990Q3, one quarter before the earlier trial's. The fund's Sharpe ratio is lower here than in `vwehx-lending-standards` (+0.59 against +0.67), because this span holds the fall of VWEHX in the third quarter of 1990.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.918 over 3 trials, under the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%, and the mean excess over VWEHX after costs and tax is below 0 (−0.003% a bar).

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +4.0% | +5.4% |
| Volatility | 2.8% | 4.6% |
| Sharpe ratio | +0.45 | +0.59 |
| Max drawdown | −15.4% | −31.4% |

The rule was in VWEHX for 51% of the time, with a beta of 0.36 to it. Its costs took 6% of its Sharpe ratio before costs.

These are my own computations from the record's daily series and bill rates, not harness checks. The Sharpe ratio over bills, the rule's against the fund's:

| Span | The rule | VWEHX |
| --- | --- | --- |
| 1990–2026 | +0.45 | +0.59 |
| 1990–2006 | +0.55 | +0.65 |
| 2010–2026 | +0.47 | +0.68 |
| 1990–2026 without 2007-07 to 2009-12 | +0.47 | +0.65 |

The drawdowns by cycle:

| Cycle | The rule | VWEHX |
| --- | --- | --- |
| 1990–1992 | −3.8% | −14.2% |
| 1998–2002 | −6.3% | −10.7% |
| 2007–2009 | −7.0% | −31.4% |
| 2020 | −2.8% | −19.7% |
| 2022–2023 | −14.3% | −14.3% |

The level did what the change could not in the early cycles: it cut the drawdown of 1990–1992 to a quarter of the fund's, and that of 1998–2002 to 59% of it. But it paid for that in the rebounds. It stayed out while banks still tightened on net after each peak, and so missed most of the gains after them. In 1991 the rule earned +5.6% against the fund's +27.1%, in 2003 +1.0% against +14.6%, and in 2009 +0.2% against +37.4%. From April to December 2020 it earned +9.1% against +17.1%. In 2022 it failed: the surveys of late 2021 and early 2022 showed net easing, so the rule held the fund through the fall of 2022. It earned −12.5% that year against the fund's −9.7%. The largest loss of the rule, −15.4%, runs from June 2020 to September 2022.

**After the source.** The split is at 2026-10-01, the report's `data_through`. Only 47 bars are after it, so the check cannot judge this trial, as the thesis said.

**Did the thesis hold?** No. The Sharpe ratio is below the fund's, and the verdict is `rejected`. With the bars from 2007-07 to 2009-12 left out, the rule's Sharpe ratio is below the fund's (+0.47 against +0.65), so the edge outside the crisis is not there. Only the third test held: the drawdown of 1998–2002 is 59% of the fund's, at most two thirds. The level of tightening is a slower signal than its change. It stays out of each downturn longer, and out of each recovery longer too, and the recoveries cost more than the downturns save. The change rule of `vwehx-lending-standards` stays the better member of the family, and its finding stands: the survey's edge in high yield is mostly in 2008, 2020 and 2022.

## What it had to do without

- **The survey's release dates before 2010,** as in the earlier trials. Each survey before 2010-04-20 counts from an estimated release.
- **A source without hindsight.** The idea of the level comes from a report that read the series' full history and from the write-up of the earlier trial. So almost no span is out of sample after the source.
- **The paper's full text,** as in the earlier trials.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the Federal Reserve's own release dates of each survey since 1990, as in `vwehx-lending-standards`.

## Literature

The thesis cites Lown and Morgan (2006), which #1628 covers, and the project's own report on `DRTSCILM`. No new literature issue was opened.
