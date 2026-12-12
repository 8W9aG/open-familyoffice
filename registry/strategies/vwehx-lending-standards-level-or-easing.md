# High-yield bonds unless banks tighten on net and more than before, from 1990

Draw `draw-1211160735`: a revise draw for a quarterly strategy in the bonds market, on `vwehx-lending-standards-level`. This thesis was written before any test.

## In brief

- **Claim:** Banks that tighten on net and more than before mark the only time to be out of high-yield bonds.
- **Rule:** Each quarter, hold VWEHX while the Fed survey's net tightening is zero or less or fell, else bills.
- **Result:** Sharpe +0.85 against VWEHX's +0.67 from 1990 to 2026, with a drawdown of 14% against 31%; candidate.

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

## The test

`uv run python scripts/backtest.py vwehx-lending-standards-level-or-easing --family`, on 2026-12-11. It ran on daily bars from 1990-10-02 to 2026-12-09 (9,113 bars), as the fourth trial of the family `hyg-lending-standards`, and reran the other three members. No earlier member's verdict changed. The rule needs two surveys, so its first decision is 1990Q4, as in `vwehx-lending-standards`.

## The result

**Update 2026-12-12 (#2746): `candidate`.** UK tax now treats a gain on a fund that was not an HMRC reporting fund for the whole holding as income. VWEHX was never a reporting fund. On the rerun, the mean excess after costs and tax is -0.000010 a period, not above 0, so the verdict is `candidate`. The paragraph below is the earlier record.

**Verdict: `paper trade`.** The deflated Sharpe ratio is 1.000 over 4 trials, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over VWEHX after costs and tax is above 0 (+0.0004% a bar). Every gating check passed.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +5.7% | +5.8% |
| Volatility | 3.4% | 4.5% |
| Sharpe ratio | +0.85 | +0.67 |
| Max drawdown | −14.4% | −31.4% |

The rule was in VWEHX for 74% of the time, with a beta of 0.57 to it. The change rule of `vwehx-lending-standards` was in for 52%, and the level rule for 51%.

These are my own computations from the record's daily series and bill rates, not harness checks. The Sharpe ratio over bills, the rule's against the fund's:

| Span | The rule | VWEHX |
| --- | --- | --- |
| 1990–2026 | +0.85 | +0.67 |
| 1990–2006 | +0.85 | +0.86 |
| 2010–2026 | +0.56 | +0.68 |
| 1990–2026 without 2007-07 to 2009-12 | +0.68 | +0.74 |

The drawdowns by cycle:

| Cycle | The rule | VWEHX |
| --- | --- | --- |
| 1990–1992 | −4.2% | −4.2% |
| 1998–2002 | −9.3% | −10.7% |
| 2007–2009 | −7.0% | −31.4% |
| 2020 | −2.8% | −19.7% |
| 2022–2023 | −14.3% | −14.3% |

The returns in the rebounds that the level rule missed, against the level rule's and the fund's:

| Year | The rule | The level rule | VWEHX |
| --- | --- | --- | --- |
| 1991 | +18.0% | +5.6% | +27.1% |
| 2003 | +8.9% | +1.0% | +14.6% |
| 2009 | +31.6% | +0.2% | +37.4% |
| 2022 | −12.5% | −12.5% | −9.7% |

The join did what it was built to do in the rebounds: it earned most of the fund's gains in 1991, 2003 and 2009, where the level rule earned almost none. But each drawdown by cycle is the larger of the two earlier rules' drawdowns. In 1990–1992 and 1998–2002 it lost as much as the change rule, so the level's protection there is gone. In 2022 it held the fund through the fall, as the level rule did, because the surveys of late 2021 and early 2022 still showed net easing. The rule's largest loss, −14.4%, is that of 2022.

**After the source.** The split is at 2026-10-01, the report's `data_through`. After it, 48 bars, the rule's Sharpe ratio is −0.00 against the fund's +0.17, with a mean excess of −0.002% a bar, below 0. The harness gives this as a warning. 48 bars are one quarter and one decision, so they say almost nothing, as the thesis said.

**Did the thesis hold?** In part. The Sharpe ratio is above the fund's and above the level rule's, and the verdict is not `rejected`. The rebound test held: the rule earned +18.0%, +8.9% and +31.6% in 1991, 2003 and 2009, against the level rule's +5.6%, +1.0% and +0.2%. But with the bars from 2007-07 to 2009-12 left out, its Sharpe ratio is below the fund's (+0.68 against +0.74), so that part is refuted, as for every earlier trial. And it is below the change rule's +0.94 over the full span. Holding the fund whenever banks ease on net, even while the easing shrinks, adds exposure that earns less than the fund on average. So the change rule of `vwehx-lending-standards` stays the best member of the family, and the family's finding stands: the survey's edge in high yield is mostly in 2008, 2020 and 2022.

## What it had to do without

- **The survey's release dates before 2010,** as in the earlier trials. Each survey before 2010-04-20 counts from an estimated release.
- **A source without hindsight.** The rule joins two rules whose results were read before this thesis, so almost no span is out of sample after the source.
- **The paper's full text,** as in the earlier trials.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the Federal Reserve's own release dates of each survey since 1990, as in the earlier trials.

## Literature

The thesis cites Lown and Morgan (2006), which #1628 covers, and the project's own report on `DRTSCILM`. No new literature issue was opened.
