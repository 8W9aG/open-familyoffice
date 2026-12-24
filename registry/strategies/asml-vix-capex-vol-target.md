## In brief

- **Claim:** Gating `ASML` on positive 200-day trend and `VIXCLS < 25` avoids stressed capex crashes (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `ASML` at 25% target vol when 200-day return is positive and `VIXCLS` is below 25; else bills.
- **Result:** +9.25%/yr, Sharpe +0.423, DD −38.37%, DSR 0.991 over 7,795 days; candidate.

## Thesis

`ASML` averages its highest daily return (+0.158%) and lowest volatility (2.462%) in calm regimes and suffers its worst tail drawdowns when implied volatility spikes. Combining a 200-day trend filter with a `VIXCLS < 25` gate tests whether avoiding stress regimes improves risk-adjusted compounding.

## Result

From `1996-01-03` to `2026-12-23` (7,795 trading days), `asml-vix-capex-vol-target` returned +9.25%/yr at 19.44% volatility (Sharpe +0.423, Sortino +0.622, max drawdown −38.37%, DSR 0.991), earning a `candidate` verdict. Across 71 trades (59.8% in market), it cut buy-and-hold `ASML`'s −90.00% drawdown by 51.6 percentage points while trailing raw buy-and-hold Sharpe (+0.423 vs +0.618). Post-2015 OOS Sharpe reached +0.755 versus +0.927 for buy-and-hold.

## Caveats

- Exiting whenever `VIXCLS >= 25` misses sharp V-shaped post-crisis rebounds in 2009 and 2020.
- Exposure-null (`p = 0.907`) indicates the gate acts as a volatility-and-drawdown brake rather than an alpha generator.
