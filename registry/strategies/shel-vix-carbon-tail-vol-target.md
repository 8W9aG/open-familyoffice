## In brief

- **Claim:** Gating `SHEL` on a 200-day uptrend and `VIXCLS < 25` avoids carbon-intensive left-tail crashes (Ilhan, Sautner, and Vilkov, 2021; Moreira and Muir, 2017).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 200-day `SHEL` return is positive and `VIXCLS < 25`; else bills.
- **Result:** +2.86%/yr, Sharpe +0.078, DD −45.56%, DSR 0.682 over 9,308 days; rejected.

## Thesis

Carbon-intensive oil majors carry steep downside tail risk during macro stress and energy crashes. Stepping into bills whenever `VIXCLS` reaches 25 or the 200-day trend turns negative seeks to cut crash losses while retaining uptrend compounding.

## Result

From `1990-01-09` to `2026-12-23` (9,308 trading days), `shel-vix-carbon-tail-vol-target` returned +2.86%/yr at 14.56% volatility (Sharpe +0.078, max drawdown −45.56%, DSR 0.682), earning a `rejected` verdict. It trailed buy-and-hold `SHEL` (+8.33%/yr, Sharpe +0.343, max drawdown −67.76%) across both full-sample and post-2016 out-of-sample (+0.242 vs. +0.480) windows while staying invested 60.2% of days.

## Caveats

- Stepping into bills during high-VIX oil rebounds forfeits `SHEL`'s dividend carry and sharp post-crash recoveries.
- `VIXCLS` measures broad equity crash fear rather than single-name option skew (`SlopeD`) studied in Ilhan, Sautner, and Vilkov (2021).
