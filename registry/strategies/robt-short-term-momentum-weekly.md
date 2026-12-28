# ROBT weekly short-term momentum

## In brief

- **Claim:** Weekly short-horizon trend following captures fast AI theme swings in `ROBT` (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Each week hold `ROBT` at a 15% volatility target when trailing 21-day return exceeds zero, else hold T-bills.
- **Result:** -1.13%/yr net, Sharpe -0.30, max drawdown -41.6% versus buy-and-hold Sharpe +0.30 over 2018–2026; rejected.

## Thesis

`ROBT` shows negative daily lag-1 autocorrelation (`-0.050`) and a `19 bps` median bid-ask spread (`docs/tickers/ROBT.md`). Testing a 21-day weekly momentum rule directly measures how fast turnover interacts with thematic ETF spreads.

## Result

Over `2,147` trading days (`2018-06-12` to `2026-12-24`), the strategy failed (`rejected`) at `-1.13%/yr` net, `10.74%` volatility, a `-0.303` net Sharpe ratio, and a `-41.60%` maximum drawdown. Trading costs consumed `124%` of its gross Sharpe ratio, well above Carver's one-third ceiling. It scored `0.188` DSR and `-5.05% ± 3.43%` FF5+momentum alpha ($R^2 = 27.8\%$), confirming that weekly turnover destroys value on a `19 bps`-spread thematic ETF.
