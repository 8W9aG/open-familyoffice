## In brief

- **Claim:** Applying a weekly volatility-managed trend filter (`VIXCLS < 25`, 18% target vol) to standalone `VGT` cuts crisis drawdowns and volatility (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `VGT` scaled to 18% target vol when its 126-day return is positive and `VIXCLS < 25`; else bills.
- **Result:** Sharpe +0.37 against +0.72 for buy and hold from 2004 to 2026, with a drawdown of 32% against 55%; candidate.

## Thesis

`VGT` exhibits strong volatility clustering (0.249 lag-1 absolute-return autocorrelation) and negative daily means in both turbulent `VIXCLS` market conditions (−0.457% in condition 3, −0.076% in condition 4). Testing a `VIXCLS < 25` cap with 18% volatility targeting measures whether volatility management protects capital or forfeits `VGT`'s secular compounding during choppy recoveries.

## Result

From `2004-08-10` to `2026-12-24` (5,631 trading days), `vgt-vix-vol-managed-trend` returned +6.01%/yr at 13.36% volatility (Sharpe +0.371, max drawdown −31.84%, DSR 0.961), earning a `candidate` verdict without passing StepM. It cut `VGT`'s maximum drawdown by 22.8 percentage points (−31.84% vs −54.65%), yet sitting in Treasury bills 31.7% of the time surrendered 9.5 percentage points of annual return (+6.01% vs +15.53%) and trailed buy-and-hold Sharpe both pre-2015 (+0.210 vs +0.571) and post-2015 OOS (+0.773 vs +1.025).

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax` (exposure null `p = 0.995`).
- Exiting `VGT` whenever `VIXCLS` exceeds 25 misses V-shaped rebounds after tech sell-offs such as 2020 and April 2025.
