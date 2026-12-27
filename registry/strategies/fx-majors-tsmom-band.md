# Twelve-month trend with a hysteresis band across seven major FX pairs

Draw `draw-1213010117`: a revise draw for a weekly strategy in the FX market, revising `fx-majors-tsmom-confirmed` (trial 2 in the `fx-majors-tsmom` family). This is trial 4 in the family, after `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `fx-majors-tsmom-carry-agree`. Their results stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** A trend rule on seven major dollar pairs that opens on a strong trend and closes at the mean trades less and earns more than bills.
- **Rule:** Each week, hold a pair long or short from one standard deviation past its one-year mean until it is back at the mean, weighted by inverse volatility, else bills.
- **Result:** Sharpe -0.03 and +1.9% a year, against bills' +2.2% a year, from 1997 to 2026, with a drawdown of 27%; rejected.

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

## The result

The test: `scripts/backtest.py fx-majors-tsmom-band`, on Yahoo Finance daily closes of the seven pairs (#933), rebalanced each week from 1997-11-11 to 2026-12-12 (7,576 daily periods). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Held pairs earn FRED OECD three-month carry (#1081). Fills pay the quoted spreads and IBKR Pro's spot FX commission (`ibkr-fx`, #1189). Then `scripts/backtest.py fx-majors-tsmom-band --family` refreshed the three earlier members, so that each record counts 4 trials. No member's verdict changed: all four are rejected.

**Verdict label: rejected.** The look-ahead oracle, `position` (78.6% mean gross exposure) and `trading speed` passed. These failed: the deflated Sharpe ratio (DSR 0.343 against 0.95, over 4 trials), StepM, and the excess after costs and tax (−0.000006 a period against `cash`). The `after the source` check warned: after Moskowitz, Ooi and Pedersen's 2009-12-31 sample end, the Sharpe ratio was +0.05 and the mean excess over bills was −0.005% a period.

All four rows come from the refreshed records in `backtests/`.

| Metric | `fx-majors-tsmom-band` (trial 4) | `fx-majors-tsmom` (trial 1) | `fx-majors-tsmom-confirmed` (trial 2) | `fx-majors-tsmom-carry-agree` (trial 3) |
| --- | --- | --- | --- | --- |
| Start | 1997-11-11 | 1997-11-11 | 1997-11-11 | 2002-06-18 |
| Total | +72.0% | +84.4% | +62.6% | +21.9% |
| A year | +1.9% | +2.1% | +1.7% | +0.8% |
| Volatility | 6.0% | 7.9% | 5.8% | 8.2% |
| Max drawdown | −26.6% | −26.5% | −23.6% | −34.9% |
| Turnover, a rebalance | 2.36% | 2.74% | 5.72% | 5.47% |
| Costs, a share of capital | 21.7% | 28.3% | 32.2% | 22.3% |
| Costs' share of the gross Sharpe ratio | 19% | 21% | 30% | 42% |
| Mean gross exposure | 78.6% | 100.0% | 70.2% | 88.3% |
| DSR (over 4 trials) | 0.343 | 0.457 | 0.274 | 0.330 |
| Sharpe ratio to 2009-12-31 | +0.74 | +0.43 | +0.59 | +0.19 |
| Sharpe ratio after 2009-12-31 | +0.05 | +0.17 | +0.12 | +0.09 |

Bills (`DTB3`) earned +2.2% a year over the same span.

**The thesis did not hold.**

- **The band cut trading, but by less than expected.** Turnover fell from trial 1's 2.74% to 2.36% a rebalance, and costs from 28.3% to 21.7% of capital. Most of the turnover that is left comes from the weekly rebalance of the inverse-volatility weights, not from the sign of the trend.
- **The baseline in the thesis was out of date.** The thesis took trial 1's costs (58% of the gross Sharpe ratio) from its write-up. The refreshed record, under the current cost model, gives 21%. So trial 1 already passed `trading speed`, and costs were not the main reason that the family failed.
- **The drawdown did not fall.** It was −26.6%, against trial 1's −26.5% on the refreshed record.
- **The trend is gone after the source.** Before 2010, the band earned a Sharpe ratio of +0.74, the best in the family, with a mean excess over bills of about +1.4% a year. After 2009, its Sharpe ratio was +0.05, and its mean excess was about −1.3% a year. A cheaper way to trade a trend does not help when the trend earns nothing.

## What it did without

- **Minor and emerging-market currencies.** Menkhoff et al. (2012) find most currency momentum outside the seven majors. The family's `wanted` entry `wm-reuters-fx-forwards` on `fx-majors-tsmom-confirmed` still applies.
- **Weights that do not trade each week.** The inverse-volatility weights move with each week's volatility estimate, so each held pair trades a small amount each week. The grammar has no buffer on the weights. A buffer on the weights could cut the rest of the turnover, but the result after 2009 shows that it would not make the rule pay.
- **FX-native borrow costs.** FX shorts pay the default 0.20% a year borrow fee (#554).

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012), Menkhoff, Sarno, Schmeling and Schrimpf (2012) and Carver (2023) are already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.90% | +1.87% |
| Sharpe ratio, net | -0.022 | -0.028 |
| Maximum drawdown | -26.6% | -27.0% |
| Costs, of capital | 21.7% | 23.1% |
| Deflated Sharpe ratio | 0.349 | 0.331 |

The verdict does not change.
