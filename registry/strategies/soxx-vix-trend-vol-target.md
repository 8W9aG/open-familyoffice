## In brief

- **Claim:** Volatility-managed trend following with a `VIXCLS < 30` filter avoids high-volatility semiconductor selloffs (Moreira and Muir, 2017; Ben-David et al., 2018).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when 200-day `SOXX` return is positive and `VIXCLS` is below 30; else bills.
- **Result:** +7.03%/yr, Sharpe +0.395, DD −47.07%, DSR 0.975 over 6,194 days; candidate.

## Thesis

`SOXX` displays persistent volatility clustering (lag-1 absolute autocorrelation 0.233) and earns positive daily means in calm `VIXCLS` regimes while posting negative means at double the volatility during VIX spikes. Combining a 200-day trend filter, a `VIXCLS < 30` gate, and 20% volatility targeting tests whether crisis avoidance improves risk-adjusted compounding.

## Result

From `2002-05-14` to `2026-12-23` (6,194 trading days), `soxx-vix-trend-vol-target` returned +7.03%/yr at 16.48% volatility (Sharpe +0.395, max drawdown −47.07%, DSR 0.975), earning a `candidate` verdict. Out of sample after 2015, Sharpe surged to +0.917. Over the full sample it cut maximum drawdown by 19.8 percentage points versus buy-and-hold `SOXX` (+13.73%/yr, Sharpe +0.537, max drawdown −66.87%) while invested 66.4% of days, though full-sample net Sharpe trailed buy-and-hold and failed StepM.

## Caveats

- Whipsaws during the choppy 2002–2008 semiconductor bear market depressed full-sample Sharpe despite an exceptional +0.917 Sharpe after 2015.
- Volatility targeting scales down exposure during high-volatility post-crash recoveries.
