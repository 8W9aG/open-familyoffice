# GOVT versus SPY equity-Treasury switch

## In brief

- **Claim:** Pairing `SPY` with `GOVT` under dual momentum should cushion equity bear markets using `GOVT`'s -0.177 equity correlation (Antonacci, 2014; Baele et al., 2020).
- **Rule:** Monthly dual-momentum holding the stronger of `SPY` or `GOVT` by 126-day return when its 200-day return exceeds zero, at 12% target volatility.
- **Result:** 6.2% a year, Sharpe 0.40, max drawdown -36.2% over 1993-12-02 to 2026-12-28; candidate.

## Thesis

[Flights to Safety](../../docs/literature/flights-to-safety.md) documents strong sovereign-bond outperformance during equity panics, and `GOVT` carries a -0.177 correlation to `SPY` (`docs/tickers/GOVT.md`). Switching monthly between `SPY` and `GOVT` tests core Treasuries as a safe harbor for U.S. large-cap equities.

## Rule

At each monthly rebalance, rank `SPY` and `GOVT` by trailing 126-day return. Hold the stronger fund scaled to 12% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 1993-12-02 to 2026-12-28, net annual return is 6.24% at 11.06% volatility (Sharpe 0.403 versus 0.455 for 1/N buy-and-hold), cutting maximum drawdown from -49.41% to -36.18%. The strategy clears DSR (0.990) and earns **candidate** status, but fails Romano-Wolf StepM, pool qualification (`null_p = 0.772`), and post-2013 out-of-sample comparison (0.410 versus 0.907 buy-and-hold). FF5 plus momentum alpha is -1.59% +/- 1.24% (0.40 market beta).

## Caveats

`GOVT` launched in 2012, so 1993 to 2012 trades `SPY` and bills only. Neither `SPY` nor `GOVT` is an HMRC reporting fund.
