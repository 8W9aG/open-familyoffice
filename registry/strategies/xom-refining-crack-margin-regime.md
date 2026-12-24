## In brief

- **Claim:** Expanding refining crack spreads boost ExxonMobil's integrated Energy Products segment (Misund, 2016).
- **Rule:** Weekly, hold `XOM` at 20% target vol when 63-day `HO=F` return beats `DCOILWTICO` and 126-day `XOM` return is positive; else bills.
- **Result:** −1.70%/yr, Sharpe −0.309, DD −59.1%, DSR 0.058 over 6,546 days; rejected.

## Thesis

ExxonMobil's Energy Products refining and fuels division earned \$9.82 billion pretax in Q3 2026, nearly matching Upstream (\$10.15 billion). Misund (2016) shows that vertical integration cushions upstream earnings volatility. When NY Harbor ULSD heating oil (`HO=F`) outperforms WTI crude (`DCOILWTICO`) over 63 days, refining margins widen.

## Result

From `2000-12-12` to `2026-12-23` (6,546 trading days), `xom-refining-crack-margin-regime` returned −1.70%/yr at 9.9% volatility (Sharpe −0.309, max drawdown −59.1%, DSR 0.058), finishing last among the ten `XOM` tests and far behind buy-and-hold (+8.03%/yr, Sharpe +0.381). Out of sample after 2013, Sharpe was +0.139 against +0.399 for buy-and-hold. It held `XOM` 28.4% of days across 133 trades and failed DSR, StepM, excess return, drawdown, and trading-speed checks.

## Caveats

- Heating oil often outperforms crude oil simply because crude is falling faster than refined fuels, placing the strategy long `XOM` during upstream earnings contractions.
- A single front-month heating-oil versus WTI proxy omits gasoline (`RB=F`), jet fuel, chemical margins, and regional Gulf Coast differentials.
