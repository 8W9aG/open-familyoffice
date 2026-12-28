# ROBT calm VIX regime trend

## In brief

- **Claim:** Gating `ROBT` on calm `VIXCLS` avoids its `-0.74%` to `-0.90%/day` stressed-volatility losses (Moreira and Muir, 2017).
- **Rule:** Each week hold `ROBT` at a 15% volatility target when `VIXCLS < 22` and trailing 126-day return exceeds zero, else hold T-bills.
- **Result:** -8.08%/yr net, Sharpe -0.97, max drawdown -52.5% versus buy-and-hold Sharpe +0.28 over 2018–2026; rejected.

## Thesis

`ROBT`'s profile shows positive daily returns in calm regimes and severe losses in high-VIX regimes (`docs/tickers/ROBT.md`). Weekly VIX gating tests whether that regime split survives live trading and `19 bps` bid-ask spreads.

## Result

Over `2,088` trading days (`2018-09-05` to `2026-12-24`), the strategy failed sharply (`rejected`) at `-8.08%/yr` net, `10.93%` volatility, a `-0.965` net Sharpe ratio, and a `-52.51%` maximum drawdown (worse than buy-and-hold's `-44.49%`). Return before costs was already negative (`DSR 0.003`), and FF5+momentum alpha hit `-11.91% ± 3.54%` ($R^2 = 24.0\%$). Weekly rebalancing whipsawed out of sharp post-spike rebounds while paying `19 bps` spreads repeatedly.
