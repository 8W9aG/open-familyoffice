## In brief

- **Claim:** Switching monthly between `ASML` and `SOXX` captures upstream bullwhip leadership during fab build-outs (Lee, Padmanabhan and Whang, 1997).
- **Rule:** Monthly, hold the stronger of `{ASML, SOXX}` by 126-day return when 200-day return is positive at 25% target vol; else bills.
- **Result:** +12.18%/yr, Sharpe +0.535, DD −46.26%, DSR 0.999 over 7,795 days; candidate.

## Thesis

Upstream lithography equipment experiences stronger order amplification than the broad semiconductor basket during capacity expansions and sharper corrections when inventories build. Switching monthly between `ASML` and `SOXX` tests whether relative momentum captures that cycle.

## Result

From `1996-01-03` to `2026-12-23` (7,795 trading days), `asml-soxx-dispersion-switch` returned +12.18%/yr at 22.16% volatility (Sharpe +0.535, Sortino +0.775, max drawdown −46.26%, DSR 0.999), earning a `candidate` verdict. Across 21 trades (72.7% in market), it trailed `1/N` (+20.39%/yr, Sharpe +0.595, DD −87.19%) on raw Sharpe while halving volatility and cutting max drawdown by 40.9 percentage points. Post-1997 OOS Sharpe closely tracked `1/N` (+0.562 vs +0.581).

## Caveats

- `SOXX` begins in July 2001, so the first five years hold only `ASML` or Treasury bills.
- Exposure-null (`p = 0.821`) confirms that drawdown compression, not excess Sharpe over exposure-matched beta, is the primary benefit.
