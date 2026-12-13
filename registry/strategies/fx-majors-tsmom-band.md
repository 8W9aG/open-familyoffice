# Twelve-month trend with a hysteresis band across seven major FX pairs

Draw `draw-1213010117`: a revise draw for a weekly strategy in the FX market, revising `fx-majors-tsmom-confirmed` (trial 2 in the `fx-majors-tsmom` family). This is trial 4 in the family, after `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `fx-majors-tsmom-carry-agree`. Their results stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **`fx-majors-tsmom` (trial 1)** held each pair long or short on the sign of its 252-day return. It earned Sharpe +0.21 net, but costs took 58% of its gross Sharpe ratio. Pairs near a zero 12-month return flipped from fully long to fully short between weeks.
- **`fx-majors-tsmom-confirmed` (trial 2)** also asked the 63-day return to agree. That gate did not cut turnover: it added the 3-month return's zero crossings. Entries and exits came 2.74 times as often as trial 1's flips. Costs took 111% of the gross Sharpe ratio, and the net Sharpe ratio was −0.06.
- **`fx-majors-tsmom-carry-agree` (trial 3)** asked the pair's carry to agree with its price against the 252-day mean. It earned Sharpe −0.34 net.
- **All three lost after 2009.** After Moskowitz, Ooi and Pedersen's 2009 sample end, trial 1's net Sharpe ratio was −0.13 and trial 2's was −0.57.

Each failure has the same cause: a rule that acts at one line trades each time the signal crosses that line. Trial 2 added a second line, and so it traded more. This revision uses one signal with two lines: a high line to open a position and a lower line to close it.

## The claim

A 12-month trend rule on the seven major dollar pairs that opens a position only on a strong trend, and keeps it until the trend is gone, trades much less than the family's earlier trials. So less of its gross return goes to costs, and its net return over bills is higher than trial 1's.

## The mechanism

Time-series momentum in currencies comes from slow central-bank rate cycles and slow adjustment of capital flows (Moskowitz, Ooi and Pedersen 2012; Menkhoff, Sarno, Schmeling and Schrimpf 2012). The trend's value is in its long runs, not in the weeks near zero. Near zero, the sign of the 12-month return is mostly noise, and a sign rule pays a spread and a commission each time it flips.

A hysteresis band (Carver 2023 calls it a buffer) removes most of those flips. A position opens only when the price is well away from its one-year mean, and it closes only when the price comes back to that mean. Between the two lines, the rule keeps what it holds. It never goes from fully long to fully short in one week: it must first close, at the mean, and then open on the other side, one standard deviation past the mean.

Those who lose to the trend are central banks that lean against it, hedgers who adjust late, and investors who move capital slowly after rate changes.

## The sources

- `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `fx-majors-tsmom-carry-agree` (this registry): trials 1 to 3 of the family, as above.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). This is the main source: the sample ends in 2009, and the paper was published in 2012, as `fx-majors-tsmom-confirmed` records. The backtest is split at the sample end.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Currency momentum strategies. *Journal of Financial Economics* 106(3), 660–684 (`docs/literature/currency-momentum.md`).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/`): the buffer to cut trading, and the one-third cost limit.

## What the dependency graph says

No ticker research report exists for these seven pairs (`docs/tickers/` has none of them). The rule reads only each pair's own price, so it uses no graph edge.

## The exact rule

- Tickers: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, the same as trials 1 to 3.
- Horizon: `weekly`.
- Family: `fx-majors-tsmom`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `window: 252`, `open: 1.0`, `close: 0`, `hold: 252`, `vol_window: 252`, `cap: 0.25`. These were fixed before the test.
- Signal: `z = zscore(price, 252)`, the close less its 252-day mean, over the standard deviation of the 252 closes.
- Score: `band(z, open, close, hold)`. The long side opens when `z > 1.0` and closes when `z <= 0`. The short side opens when `z < −1.0` and closes when `z >= 0`. A side also closes when no bar of the last 252 was past its opening line.
- Sizing: `side: sign`, so a pair with a score of 0 is not held and its share earns `DTB3`. The held pairs have `inverse_volatility` weights over 252 days, with a cap of 25% for each pair.
- Each held pair earns its FRED OECD three-month base-minus-quote carry (#1081).

## The result expected, and what refutes it

Expected:

- Turnover a rebalance below trial 1's 2.7%, and costs below one third of the gross Sharpe ratio, so the `trading speed` check passes.
- A maximum drawdown smaller than trial 1's 40.1%.
- A net return over `cash` above zero, and a net Sharpe ratio above trial 1's +0.21.

Refuted if the net excess return over `cash` is at or below zero, or if costs still take more than one third of the gross Sharpe ratio. The family's earlier result after 2009 makes a negative return after the source's sample end likely. If that happens, the band only lowered the cost of a trend that is gone, and the thesis does not hold after the source.
