## In brief

- **Claim:** Rotating monthly between `VGT` and long-duration Treasuries (`TLT`, −0.243 daily correlation) pairs technology compounding with crisis bond convexity (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `TLT` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.29 against +0.60 for 1/N from 2003 to 2026, with a drawdown of 38% against 34%; rejected.

## Thesis

`VGT` and `TLT` correlate at −0.243 daily across 5,762 sessions, offering one of the cleanest negative equity-bond correlations in the registry. Testing monthly dual momentum between them measures whether active trend rotation outperforms a static 50/50 equity-bond barbell across both deflationary and inflationary rate shocks.

## Result

From `2003-06-03` to `2026-12-24` (5,930 trading days), `vgt-tlt-duration-barbell` returned +4.83%/yr at 14.83% volatility (Sharpe +0.289, max drawdown −38.35%, DSR 0.919), earning a `rejected` verdict. Static `1/N` beat it on every dimension (+8.38%/yr, Sharpe +0.604, max drawdown −33.71%), both pre-2013 (+0.180 vs +0.577) and post-2013 OOS (+0.594 vs +0.934; exposure null `p = 1.000`), as dual momentum whipsawed during the 2022–2023 bond bear market while `TLT` also incurred UK offshore income tax.

## Caveats

- Rejected on Deflated Sharpe Ratio (`DSR 0.919 < 0.95`) and dominated by static 50/50 `VGT`/`TLT` on return, Sharpe, and maximum drawdown.
- `TLT` lacks HMRC approved offshore reporting-fund status, amplifying UK tax drag on rotated bond gains.
