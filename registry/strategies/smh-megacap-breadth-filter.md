## In brief

- **Claim:** Confirming `SMH` trends with both mega-cap AI design (`NVDA`) and EUV lithography (`ASML`) filters narrow sector rallies (Glosten et al., 2021).
- **Rule:** Weekly, hold `SMH` at 20% target vol when both `NVDA` and `ASML` have positive 63-day returns; else bills.
- **Result:** +1.89%/yr, Sharpe +0.072, DD −39.85%, DSR 0.645 over 6,613 days; rejected.

## Thesis

Because `SMH` allows single-stock weights up to 20%, narrow rallies driven by one stock risk sharp reversals. Requiring simultaneous 63-day uptrends in both `NVDA` and `ASML` tests whether cross-chain mega-cap breadth outperforms unfiltered `SMH`.

## Result

From `2000-09-06` to `2026-12-23` (6,613 trading days), `smh-megacap-breadth-filter` returned +1.89%/yr at 13.90% volatility (Sharpe +0.072, Sortino +0.100, max drawdown −39.85%, DSR 0.645), earning a `rejected` verdict. Although it cut drawdown from −84.63% to −39.85%, requiring two high-volatility names to align triggered 102 whipsaw trades (50.8% time in market) and produced a −0.147 Sharpe before 2013.

## Caveats

- High idiosyncratic volatility in `NVDA` and `ASML` creates frequent false exits even when broad semiconductor capex remains healthy.
- Compared with `smh-equipment-capex-lead` (+0.329 Sharpe, −29.84% DD), equipment makers (`AMAT`, `LRCX`) proved far cleaner sector proxies than mega-cap leaders.
