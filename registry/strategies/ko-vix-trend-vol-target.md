## In brief

- **Claim:** Volatility-managed trend following preserves `KO`'s low-beta compounding while capping crisis drawdowns (Moreira and Muir, 2017; Baker, Bradley and Wurgler, 2011).
- **Rule:** Weekly, hold `KO` at 20% target vol when 200-day `KO` return is positive and `VIXCLS` is below 30; else bills.
- **Result:** +6.50%/yr, Sharpe +0.330, DD −39.9%, DSR 0.978 over 9,308 days; candidate.

## Thesis

`KO` exhibits strong volatility clustering (lag-1 absolute return autocorrelation 0.260) and earns +0.065%/day in calm `VIXCLS` regimes versus near zero during stressed regimes. Scaling `KO` to a 20% volatility target when its 200-day trend is positive and `VIXCLS` is below 30 tests whether crisis avoidance sustains risk-adjusted compounding.

## Result

From `1990-01-09` to `2026-12-23` (9,308 trading days), `ko-vix-trend-vol-target` returned +6.50%/yr at 13.7% volatility (Sharpe +0.330, max drawdown −39.9%, DSR 0.978), clearing the Deflated Sharpe Ratio gate and earning a `candidate` verdict. Out of sample after 2015, Sharpe rose to +0.551. It stayed invested 66.1% of days and cut maximum drawdown by 15.5 percentage points versus buy-and-hold `KO` (+10.56%/yr, Sharpe +0.447, max drawdown −55.4%), though it lagged buy-and-hold on net Sharpe and failed StepM.

## Caveats

- Sitting in three-month bills during 33.9% of sessions forfeits dividend reinvestment and post-panic rebounds, leaving net Sharpe 0.117 below passive `KO`.
- Unlike `xom-vix-trend-vol-target` (rejected, DSR 0.804), `KO`'s lower beta (0.55) and smoother trends allow the rule to clear DSR 0.978, yet it still fails to beat buy-and-hold after costs and tax.
