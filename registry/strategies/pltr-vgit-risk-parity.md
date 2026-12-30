# PLTR and VGIT unconditional risk-parity barbell

## In brief

- **Claim:** Unconditional inverse-volatility risk parity between `PLTR` and intermediate U.S. Treasuries (`VGIT`) delivers low-beta risk-adjusted return without requiring a trend filter.
- **Rule:** Monthly, hold `PLTR` and `VGIT` weighted inversely by trailing 63-day volatility and scaled to a 10% annualized volatility target, with no trend filter.
- **Result:** 2010-03-02 to 2026-12-29: +3.33%/yr, 5.19% vol, Sharpe +0.36, max drawdown -21.51%; rejected.

## Thesis

Grounded in DeMiguel, Garlappi, and Uppal (2009) and Moreira and Muir (2017), this strategy serves as a clean ablation test: does pure inverse-volatility risk parity between a 69%-volatility growth stock (`PLTR`) and intermediate Treasuries (`VGIT`) work without trend timing or a real-asset diversifier (`GLD`)?

## Backtest results

Over 4,234 periods from 2010-03-02 through 2026-12-29, `pltr-vgit-risk-parity` returned +3.33%/yr at 5.19% volatility, a +0.36 Sharpe ratio (well below `1/N`'s +0.60), and a -21.51% maximum drawdown. Mean gross exposure was 1.00 (100% time in market).

- **Multiple-testing and factor checks:** Failed DSR (0.928 against the 0.95 threshold) and failed StepM on alpha. FF5 + momentum alpha was +2.51% ± 1.15% with a market beta of -0.031 ± 0.007 ($R^2 = 0.125$).
- **Out-of-sample (after 2015-12-31, 2,763 periods):** Sharpe +0.62 versus +0.77 for `1/N`.
- **Excess-over-benchmark check:** Failed (-0.0826 monthly Sharpe gap, p = 0.9256 over 202 months).

## Caveats and next steps

The ablation answers the question decisively: in 2022, inflation and Federal Reserve rate hikes hit both intermediate Treasuries (`VGIT`) and long-duration software (`PLTR`, -84.62%) simultaneously. Because the rule held both sleeves unconditionally, its Sharpe fell to +0.36 and failed DSR. Adding the 200-day trend filter and `GLD` (`pltr-gld-vgit-all-weather`) rescues the concept completely (+0.64 Sharpe, DSR 0.998, StepM pass, -15.43% max drawdown). Marked `rejected`.
