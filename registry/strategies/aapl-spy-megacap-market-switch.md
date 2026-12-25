# AAPL versus SPY mega-cap and broad market switch

## In brief

- **Claim:** Switching monthly between `AAPL` and `SPY` with a 200-day trend filter and 15% volatility target harvests Apple's alpha while capping single-stock drawdowns.
- **Rule:** Monthly, hold the stronger of `AAPL` or `SPY` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.69 vs +0.53 for 1/N (1981–2026), +13.18%/yr, max drawdown −32.61% vs −76.89%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

`AAPL` has a 0.486 correlation and 1.10 beta to `SPY` (`docs/tickers/AAPL.md`). Rotating into `SPY` when Apple loses relative strength and into Treasury bills when both trend negative cuts Apple's 81.80% crash risk by more than half.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +13.18% | +17.61% |
| Annualized volatility | 13.86% | — |
| Net Sharpe | +0.694 | +0.532 |
| Net Sortino | +1.012 | — |
| Max drawdown | −32.61% | −76.89% |
| Trades / Time in market | 23 / 76.9% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2013 OOS Sharpe | +0.911 | +1.002 |

## Caveats

- **Full-sample versus OOS:** The strategy delivered the largest full-sample Sharpe lift (+0.161 over 1/N) across all ten rules, but lagged equal-weight buy-and-hold slightly after 2013 (+0.911 vs +1.002).
- **Listing date:** `SPY` began trading in January 1993, so pre-1993 bars hold `AAPL` or bills.
