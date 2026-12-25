# TSM leading-edge silicon stack winner-take-all rotation

## In brief

- **Claim:** Holding the single strongest stock across the five-link leading-edge silicon stack each month captures secular AI and foundry leaders.
- **Rule:** Monthly, hold the top-1 stock among `TSM`, `ASML`, `NVDA`, `AVGO`, and `AMD` by 126-day return if its 200-day return is positive, scaled to 18% volatility, else bills.
- **Result:** +8.28%/yr, Sharpe +0.323, DD −58.85%, DSR 0.986 over 11,588 days; candidate.

## The claim and mechanism

Leading-edge silicon value shifts across EUV equipment (`ASML`), foundry capacity (`TSM`), and fabless designers (`NVDA`, `AVGO`, `AMD`). A top-1 monthly momentum rule tests whether concentrating in the prevailing winner beats holding the stack equally.

## Results (1981-01-05 to 2026-12-24, 11,588 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +8.28% | +20.05% |
| Annualized volatility | 16.99% | — |
| Net Sharpe | +0.323 | +0.538 |
| Net Sortino | +0.468 | — |
| Max drawdown | −58.85% | −90.85% |
| Trades / Time in market | 27 / 76.0% | — |
| DSR / StepM | 0.9857 / Failed | — |
| Post-2009 OOS Sharpe | +1.067 | +1.090 |

## Caveats

- **High drawdown and whipsaw:** Although post-2009 OOS Sharpe nearly matched 1/N (+1.067 vs +1.090) and max drawdown dropped 32.0 percentage points from 1/N's −90.85%, concentrating in one volatile chip stock still suffered a −58.85% drawdown and trailed 1/N over the full 45-year span (pre-1995 bars hold `AMD` alone).
