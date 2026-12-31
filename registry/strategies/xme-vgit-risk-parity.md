# XME and VGIT unconditional risk-parity barbell

## In brief

- **Claim:** Unconditional inverse-volatility pairing of `XME` and `VGIT` tests whether zero bond correlation alone overcomes mining busts without trend filters.
- **Rule:** Monthly hold `XME` and `VGIT` weighted inversely by 63-day volatility and scaled to a 10% volatility target.
- **Result:** 2006-10-03 to 2026-12-30: +2.75%/yr, 6.30% vol, Sharpe +0.20, max drawdown -20.71%; rejected.

## Thesis

Grounded in Fama and French (1988), DeMiguel, Garlappi, and Uppal (2009), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). This ablation strips away both the 200-day trend filter and the `GLD` sleeve to test whether pure inverse-volatility risk parity between `XME` and intermediate Treasuries (`VGIT`) delivers acceptable risk-adjusted returns.

## Evidence

Over 5,092 bars (`2006-10-03` to `2026-12-30`), the ablation slashed max drawdown from `-81.60%` (`1/N`) to `-20.71%` and held market beta to `+0.140 ± 0.009` ($R^2 = 0.236$). However, net return dropped to `+2.75%/yr` (`6.30%` volatility, Sharpe `+0.20` vs `1/N` `+0.23`), with negative FF5-plus-momentum alpha (`-0.20% ± 1.17%`). Both DSR (`0.818` vs `0.95`) and StepM failed, yielding `rejected`.

## Next

Keep `xme-vgit-risk-parity` rejected: risk budgeting `XME` with bonds alone compresses drawdowns but cannot generate positive net alpha without non-Treasury growth or hard-asset engines.
