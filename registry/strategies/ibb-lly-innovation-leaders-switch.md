## In brief

- **Claim:** Monthly momentum switching between `IBB` and `LLY` tests whether R&D innovation leaders improve biotech risk-adjusted returns (Cohen, Diether and Malloy, 2013).
- **Rule:** Monthly, hold the stronger of `IBB` or `LLY` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +8.51%/yr, Sharpe +0.328, DD −40.82%, DSR 0.992 over 13,547 days; candidate.

## Thesis

Cohen, Diether and Malloy (2013) show that equity markets underreact to firms with persistent R&D-to-innovation track records. Pairing `IBB` with `LLY` under a monthly 126-day momentum switch and 200-day trend gate tests whether concentrating into a leading commercial innovator cuts sector drawdown.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `ibb-lly-innovation-leaders-switch` returned +8.51%/yr at 13.85% volatility (Sharpe +0.328, Sortino +0.472, max drawdown −40.82%, DSR 0.992), earning a `candidate` verdict. It failed StepM on alpha against zero. Across 42 trades (70.8% time in market), it cut maximum drawdown by 21.6 percentage points versus equal-weight `{IBB, LLY}` (−40.82% vs. −62.42%), while trailing on Sharpe (+0.328 vs. +0.390). Post-2009 out-of-sample Sharpe reached +0.895 vs. +0.969 for equal weight.

## Caveats

- History from 1973 to 2001 predates `IBB` and reflects `LLY` trend-following alone.
- Selecting `LLY` with hindsight of its GLP-1 commercial success introduces strong survivorship bias.
