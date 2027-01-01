# A six-month warning for covered calls when banks tighten

Draw `draw-0101224552` revises `covered-call-lending-standards-trend` in the `covered-call-lending-standards` family. This is trial three.

## In brief

- **Claim:** A shorter trend signal lets covered-call investors exit sooner when credit tightens.
- **Rule:** Each quarter hold bills if banks tighten on net and CBOE-BXMD gained nothing or lost over 126 trading days, otherwise hold CBOE-BXMD.
- **Result:** Sharpe +0.65 against CBOE-BXMD's +0.57 from 1990 to 2026, with a drawdown of 32% against 47%; candidate.

## Claim and mechanism

The previous yearly signal sometimes kept the position through the steepest losses. Six months should catch deterioration sooner. Tighter credit forces borrowers to cut investment as loans mature. Investors slow to mark down earnings bear the continuing equity losses. A call premium offsets only part of that decline. A shorter signal also risks selling into temporary weakness and missing the rebound.

## Sources and graph

[Moskowitz, Ooi and Pedersen, Table 2A](https://pages.stern.nyu.edu/~lpederse/papers/TimeSeriesMomentum.pdf) test six months of momentum with a three-month hold on futures and forwards through December 2009 (no final day given, published online 2011-12-11). I use that horizon with the parent's total return and cash alternative. The credit rationale follows Lown and Morgan (2006) through the parent. Neither paper tests this combination.

The CBOE-BXMD ticker page and section 4 of the DRTSCILM report show no usable graph predictors at any lag. BXMD has no separate research report. The rule uses no graph edge.

## Rule and prediction

At each quarter start use the latest public Fed survey. Hold three-month bills if net tightening for large and middle-market business loans (DRTSCILM) exceeds zero and the CBOE-BXMD reinvested return over 126 trading days is zero or negative. Otherwise hold the full S&P 500 buy-write index with monthly 30-delta calls. Include roll and trading costs.

I expect a higher Sharpe than buy-and-hold both overall and after 2009, with a smaller full-period drawdown. Failure on any comparison refutes the claim. The parent's results already informed this revision, so the later period is not an independent validation.

## Test and result

From 3 July 1990 through 30 December 2026 the harness scored the rule a **candidate**. Annual return was 9.82% against 9.88% for buy-and-hold. Lower volatility (12.74% against 15.40%) accounts for the higher Sharpe. The yearly version scored +0.58 with the same 32.35% maximum drawdown as this revision. Time invested changed by just four days across 9,185 observations.

The thesis failed after the source. In the 4,271 observations after December 2009 the six-month rule scored +0.73 against +0.83 for buy-and-hold and +0.74 for the yearly version. Mean excess return was −0.006% per period. The harness treats this as a warning. Shortening the signal did not fix the weakness that prompted the revision.

## Limits and literature

The index includes simulated history. Earlier option costs rely on later quotes. Before April 2010 the survey release dates are estimated, so the spec requests the Fed's actual release calendar. No new literature issues were needed. The repository covers time series momentum in `docs/literature/time-series-momentum.md` and Lown and Morgan in #1628.
