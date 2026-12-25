# TSM versus GLD foundry chokepoint and gold barbell

## In brief

- **Claim:** Rotating monthly between `TSM` and `GLD` with a 200-day trend filter and 15% volatility target cushions Taiwan foundry drawdowns.
- **Rule:** Monthly, hold the stronger of `TSM` or `GLD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +6.06%/yr, Sharpe +0.348, DD −39.87%, DSR 0.968 over 7,143 days; candidate.

## The claim and mechanism

`TSM` carries 43.67% volatility, an 84.63% fifteen-year historical drawdown, and 0.105 daily correlation to `GLD` (`docs/tickers/TSM.md`). Pairing the global leading-edge foundry hub (Acemoglu et al., 2012) with physical gold tests whether an orthogonal monetary hedge compresses semiconductor crash risk.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +6.06% | +15.84% |
| Annualized volatility | 14.37% | — |
| Net Sharpe | +0.348 | +0.539 |
| Net Sortino | +0.498 | — |
| Max drawdown | −39.87% | −84.63% |
| Trades / Time in market | 17 / 79.7% | — |
| DSR / StepM | 0.9681 / Failed | — |
| Post-2013 OOS Sharpe | +0.595 | +0.981 |

## Caveats

- **Right-tail drag:** While cutting max drawdown by 44.8 percentage points, vol targeting and 200-day trend exits sacrificed `TSM`'s positive-skew surges (+0.58 skew), trailing 1/N in both full-sample and post-2013 OOS Sharpe (+0.595 vs +0.981).
