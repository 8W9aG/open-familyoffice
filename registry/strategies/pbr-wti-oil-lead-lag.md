# PBR driven by short-horizon WTI crude momentum

## In brief

- **Claim:** Short-horizon spot crude oil momentum leads weekly `PBR` returns due to delayed investor incorporation (Driesprong, Jacobsen, and Maat, 2008).
- **Rule:** Each week hold `PBR` scaled to a 25% volatility target whenever FRED spot WTI crude (`DCOILWTICO`) posted a positive trailing 21-day return; otherwise hold three-month Treasury bills.
- **Result:** Across 2000-11-14 to 2026-12-21 (6,563 days), the rule compounded at +2.22%/yr (Sharpe +0.109, DSR 0.712, max drawdown -76.2%) versus +9.51%/yr (Sharpe +0.392, max drawdown -95.4%) for buy-and-hold `PBR`; rejected.

## Thesis

Driesprong, Jacobsen, and Maat (2008) (`docs/literature/striking-oil-equity-predictability.md`) show that investors underreact to crude oil price moves. For an emerging-market oil ADR, short-horizon crude momentum might lead weekly equity returns.

## Test

Each week the rule holds `PBR` at a 25% annualized volatility target whenever `DCOILWTICO`'s trailing 21-day return is positive, holding Treasury bills otherwise.

## Findings

Short-horizon crude momentum delivered weak positive returns (+2.22%/yr, Sharpe +0.109, DSR 0.712) at 19.05% volatility and -76.2% max drawdown (53.9% time in market). Weekly turnover drag and Brazilian political noise overwhelmed any oil lead-lag effect (`exposure null p = 0.919`).
