## In brief

- **Claim:** Scaling standalone `IBKR` exposure to 20% target volatility when its 126-day trend is positive and `VIXCLS` stays below 25 tames single-stock crisis drawdowns (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `IBKR` scaled to 20% target vol when 126-day return is positive and `VIXCLS < 25`; else bills.
- **Result:** +4.73%/yr, Sharpe +0.288, DD -52.55%, DSR 0.896 over 4,814 days; rejected.

## Thesis

`IBKR` exhibits 35.33% annual volatility, strong volatility clustering (0.258 lag-1 absolute autocorrelation), and a 63.66% crisis drawdown in 2008–2009. Applying Moreira and Muir's (2017) volatility management with a `VIXCLS < 25` gate tests whether standalone risk scaling improves risk-adjusted returns on an electronic broker.

## Result

From `2007-11-06` to `2026-12-24` (4,814 trading days), `ibkr-vix-vol-managed-trend` returned +4.73%/yr at 15.78% volatility (Sharpe +0.288, Sortino +0.416, max drawdown −52.55%, DSR 0.896), earning a `rejected` verdict. Across 60 trades (56.4% time in market), it sacrificed over 10 percentage points of annual compounding relative to buy-and-hold `IBKR` (+4.73% vs +14.95%, Sharpe +0.288 vs +0.550; post-2015 OOS +0.195 vs +0.770) because `IBKR` rebounds sharply during high-volatility trading surges when the `VIXCLS < 25` gate locks the strategy in bills.

## Caveats

- Electronic brokerages earn windfall trading volume and stock-lending fees during elevated volatility, making a hard `VIXCLS < 25` cutoff structurally counterproductive.
- Fails DSR (0.896 vs 0.95), StepM, `excess after costs and tax`, and exposure null (`p = 0.893`).
