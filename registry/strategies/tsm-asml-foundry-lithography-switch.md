# TSM versus ASML foundry and EUV lithography bottleneck switch

## In brief

- **Claim:** Switching monthly between `TSM` and `ASML` captures capex-to-wafer leadership handoffs between EUV lithography and leading-edge foundry production.
- **Rule:** Monthly, hold the stronger of `TSM` or `ASML` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +5.95%/yr, Sharpe +0.323, DD −42.54%, DSR 0.964 over 7,796 days; candidate.

## The claim and mechanism

`ASML` supplies EUV scanners exclusively to leading-edge foundries led by `TSM` (Barrot and Sauvagnat, 2016; `docs/tickers/TSM.md`). Rotating between the two irreplaceable bottlenecks tests whether monthly momentum captures cyclical capex-versus-wafer leadership while capping drawdowns.

## Results (1996-01-03 to 2026-12-24, 7,796 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +5.95% | +23.32% |
| Annualized volatility | 13.96% | — |
| Net Sharpe | +0.323 | +0.664 |
| Net Sortino | +0.468 | — |
| Max drawdown | −42.54% | −86.47% |
| Trades / Time in market | 20 / 76.8% | — |
| DSR / StepM | 0.9638 / Failed | — |
| Post-2013 OOS Sharpe | +0.655 | +0.987 |

## Caveats

- **Shared cycle:** Both `TSM` and `ASML` ride the same leading-edge capex cycle, so switching between them cut drawdown by 43.9 percentage points but gave up more than half of 1/N's Sharpe ratio (+0.323 vs +0.664).
