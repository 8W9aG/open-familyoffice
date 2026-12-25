# VHT versus SCHD healthcare and dividend quality barbell

## In brief

- **Claim:** Rotating monthly between `VHT` and `SCHD` tests whether switching between defensive healthcare and high-dividend quality stocks improves downside control.
- **Rule:** Monthly, hold the stronger of `VHT` or `SCHD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +5.30%/yr, Sharpe +0.350, DD −28.36%, DSR 0.950 over 5,551 days; candidate.

## The claim and mechanism

Both `VHT` (16.88% volatility) and `SCHD` emphasize cash-generative defensive equities (`docs/tickers/VHT.md`, `docs/literature/demographics-industry-returns.md`). Monthly momentum tests whether rotating between healthcare and dividend payers beats holding both statically.

## Results (2004-12-02 to 2026-12-24, 5,551 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +5.30% | +10.11% |
| Annualized volatility | 12.71% | — |
| Net Sharpe | +0.350 | +0.618 |
| Net Sortino | +0.487 | — |
| Max drawdown | −28.36% | −39.38% |
| Trades / Time in market | 20 / 78.5% | — |
| DSR / StepM | 0.9502 / Failed | — |
| Post-2013 OOS Sharpe | +0.418 | +0.853 |

## Caveats

- **Low dispersion and offshore tax:** Because `VHT` and `SCHD` share low volatility, monthly switching cut drawdown by 11.0 points (−28.36% vs −39.38%) but surrendered 481 bps per year to 1/N, worsened by UK offshore income tax on non-reporting `SCHD`.
