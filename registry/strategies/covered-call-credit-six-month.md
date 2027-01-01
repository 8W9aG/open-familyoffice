# A six-month warning for covered calls when banks tighten

Draw `draw-0101224552` revises `covered-call-lending-standards-trend` in the `covered-call-lending-standards` family. This is trial three.

## Claim and mechanism

The previous yearly signal sometimes kept the position through the steepest losses. Six months should catch deterioration sooner. Tighter credit forces borrowers to cut investment as loans mature. Investors slow to mark down earnings bear the continuing equity losses. A call premium offsets only part of that decline. A shorter signal also risks selling into temporary weakness and missing the rebound.

## Sources and graph

[Moskowitz, Ooi and Pedersen, Table 2A](https://pages.stern.nyu.edu/~lpederse/papers/TimeSeriesMomentum.pdf) test six months of momentum with a three-month hold on futures and forwards through December 2009 (no final day given, published online 2011-12-11). I use that horizon with the parent's total return and cash alternative. The credit rationale follows Lown and Morgan (2006) through the parent. Neither paper tests this combination.

The CBOE-BXMD ticker page and section 4 of the DRTSCILM report show no usable graph predictors at any lag. BXMD has no separate research report. The rule uses no graph edge.

## Rule and prediction

At each quarter start use the latest public Fed survey. Hold three-month bills if net tightening for large and middle-market business loans (DRTSCILM) exceeds zero and the CBOE-BXMD reinvested return over 126 trading days is zero or negative. Otherwise hold the full S&P 500 buy-write index with monthly 30-delta calls. Include roll and trading costs.

I expect a higher Sharpe than buy-and-hold both overall and after 2009, with a smaller full-period drawdown. Failure on any comparison refutes the claim. The parent's results already informed this revision, so the later period is not an independent validation.
