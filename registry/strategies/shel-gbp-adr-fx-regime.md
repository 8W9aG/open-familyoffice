## In brief

- **Claim:** Conditioning `SHEL` on sterling strength captures ADR currency translation and cross-border flows (Gagnon and Karolyi, 2010).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 63-day `DEXUSUK` return is positive and 126-day `SHEL` return is positive; else bills.
- **Result:** +2.51%/yr, Sharpe −0.005, DD −44.48%, DSR 0.487 over 10,649 days; rejected.

## Thesis

`SHEL` is a USD-priced NYSE ADR representing two UK ordinary shares. Because sterling moves enter ADR prices directly (+0.201 daily correlation with `DEXUSUK` over 1995–2026), owning `SHEL` only during sterling uptrends tests whether currency momentum adds net alpha.

## Result

From `1984-09-18` to `2026-12-23` (10,649 trading days), `shel-gbp-adr-fx-regime` returned +2.51%/yr at 12.63% volatility (Sharpe −0.005, max drawdown −44.48%, DSR 0.487), earning a `rejected` verdict. It trailed buy-and-hold `SHEL` (+13.19%/yr, Sharpe +0.459, max drawdown −67.76%) and posted post-2004 out-of-sample Sharpe of +0.104 versus +0.384 for buy-and-hold while invested 37.6% of days.

## Caveats

- Because Shell earns revenue mostly in US dollars while reporting in London, sterling weakness often lifts London ordinary shares and offsets ADR translation drag.
- The 1984–1993 segment includes Yahoo Finance's pre-1994 `SHEL` splice artifacts.
