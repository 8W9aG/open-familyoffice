# PLTR, GLD, and BTC-USD convexity-and-hard-asset triad

## In brief

- **Claim:** Pairing `PLTR`'s software-driven right-tail convexity with zero-correlation gold (`GLD`) and digital scarcity (`BTC-USD`) under trend-filtered inverse-volatility sizing captures high Sharpe at ultra-low equity beta.
- **Rule:** Monthly, hold each of `PLTR`, `GLD`, and `BTC-USD` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 16% target volatility, holding T-bills otherwise.
- **Result:** 2005-10-04 to 2026-12-29: +13.98%/yr, 14.62% vol, Sharpe +0.86, max drawdown -32.06%; candidate.

## Thesis

`docs/tickers/PLTR.md` shows that `PLTR` carries 69.34% annualized volatility, strong positive skewness (+1.12), and near-zero daily correlation with `GLD` (0.092) and low correlation with `BTC-USD` (0.263). Grounded in Klemperer (1995) and Moskowitz, Ooi, and Pedersen (2012), inverse-volatility weighting automatically sizes down `PLTR` and `BTC-USD` while keeping a convexity sleeve that compounds alongside bullion without importing S&P 500 beta.

## Backtest results

Over 6,644 periods from 2005-10-04 through 2026-12-29, `pltr-gld-btc-triad` compounded at +13.98%/yr with 14.62% volatility, a +0.86 Sharpe ratio, a 1.25 Sortino ratio, and a -32.06% maximum drawdown versus -59.85% for equal-weight `1/N`. Mean gross exposure was 0.59 (77.2% time in market).

- **Multiple-testing and factor checks:** Passed both the deflated Sharpe ratio check (DSR 1.000) and StepM on alpha at 10% FWER. FF5 + momentum regression delivered +12.16% ± 3.08% annualized alpha with a market beta of +0.072 ± 0.019 ($R^2 = 0.053$).
- **Out-of-sample (after 2009-12-31, 5,575 periods):** Sharpe +0.97 versus +0.90 for `1/N`.
- **Excess-over-benchmark check:** Failed the one-sided monthly Sharpe gap test (-0.0413, p = 0.7927 over 255 months) because `1/N` held uncapped exposure through `BTC-USD` and `PLTR` bull runs at nearly double the drawdown.

## Caveats and next steps

`PLTR` enters the triad on 2020-09-30 and `BTC-USD` on 2014-09-17, so the first nine years reflect trend-filtered `GLD` alone. The strategy remains `prelive` as a high-Sharpe, near-zero-beta `candidate`.
