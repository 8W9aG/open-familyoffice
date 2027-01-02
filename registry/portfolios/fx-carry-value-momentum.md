# G10 currency carry, value and momentum, at minimum variance

Draw `draw-1202152524`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Currency carry, value and momentum earn at different times, so a minimum-variance mix beats its best sleeve with a smaller drawdown.
- **Rule:** Hold `g10-fx-carry`, `fx-g10-value-band` and `g10-fx-momentum-3m` on seven dollar pairs, with shrunk minimum-variance weights over 252 daily returns.
- **Result:** Sharpe +0.06 against buy and hold's +0.11 from 1996 to 2026, with a drawdown of 15% against 27%; rejected.

## The claim

Carry, value and momentum in currencies earn their returns at different times. Value and momentum are negatively correlated, and carry loses in crashes when momentum often gains. So a portfolio of the registry's three cross-sectional G10 currency strategies, one for each style, weighted by shrunk minimum variance, has a higher net Sharpe ratio than its best sleeve, with a smaller drawdown.

The draw asked for a daily portfolio. The registry's daily FX strategies are calm-market filters on one pair (`aud-calm-filter`, `yen-calm-filter`, `yen-calm-filter-smoothed`), not styles, so none is a sleeve here. A portfolio's horizon is its finest sleeve's, so this one is monthly.

## The mechanism

Momentum buys currencies that have risen; value buys those that have fallen over five years, so the two take opposite sides much of the time. Carry is long high-rate currencies, which fall together in crashes, while momentum turns short a currency after it starts to fall. Each style alone carries its own risk, and much of that risk cancels in the mix. The ones who lose are the investors who hold one style alone through its bad years.

## The sources

- Asness, Moskowitz and Pedersen (2013), "Value and momentum everywhere", Journal of Finance 68(3): value and momentum are negatively correlated within and across asset classes, currencies among them.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md` and `docs/literature/currency-momentum.md`: carry loses when global FX volatility rises; currency momentum earns returns of its own.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), reviewed in `docs/literature/carry.md`.
- Ledoit and Wolf (2004) for the shrunk covariance, as in `commodities-hourly-minvar`.

## The exact rule

- Sleeves, each a cross-sectional strategy on the same seven dollar pairs (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY):
  - `g10-fx-carry`: quarterly, the two highest-carry pairs long and the two lowest short. Candidate.
  - `fx-g10-value-band`: quarterly, five-year reversal with a ±10% band. Rejected alone.
  - `g10-fx-momentum-3m`: monthly, the sign of each pair's three-month return. Rejected alone.
- Weighting: `shrunk_min_variance`, over a trailing window of 252 daily returns, with orders netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than carry's -30.5%, and small or negative correlations between the sleeves.

Refuted if the net Sharpe ratio is at or below the best sleeve's, or the deflated Sharpe ratio is below the harness's level.

## The result

The harness says **candidate**, but the portfolio earned less than bills from 2004 on. Run on 1996-11-01 to 2026-12-02, 7,819 daily periods, with each pair's carry, quoted spread and IBKR's FX commission.

| Metric | Portfolio, net | Buy and hold (USDJPY only) |
| --- | --- | --- |
| A year | +2.8% | +3.8% |
| Volatility | 5.5% | 7.5% |
| Sharpe ratio | +0.52 | +0.54 |
| Max drawdown | -14.7% | -23.5% |

- The deflated Sharpe ratio is 0.998 and StepM rejects zero alpha. Its mean excess over the benchmark is below 0, so the excess check fails, and the label is candidate. The benchmark is USDJPY alone, as for `g10-fx-carry` (#1184, #1422).
- **The sleeves are negatively correlated, as the claim says.** On daily returns from 2004: carry and value -0.39, carry and momentum -0.19, value and momentum -0.15. The mix's drawdown, -14.7%, is half of carry's -30.5% and momentum's -28.5%.
- **Its Sharpe ratio is above its best sleeve's on every span**, as the claim says:

  | From | Portfolio | `g10-fx-carry` | `fx-g10-value-band` | `g10-fx-momentum-3m` |
  | --- | --- | --- | --- | --- |
  | 1996 | 0.52 | 0.41 | 0.43 | 0.25 |
  | 2004 | 0.53 | 0.32 | 0.25 | 0.03 |
  | 2013 | 0.38 | 0.30 | 0.24 | -0.10 |

- **But those Sharpe ratios are of total return, bills included.** Minimum variance holds the low-risk mix, and idle cash earns bills. Over bills, its Sharpe ratio is 0.10 over the whole run, -0.28 from 2004, and -0.77 from 2013. From 2004 it made 1.1% a year, while three-month bills averaged 1.8%. So after costs, its currency positions lost money from 2004 on.
- Before October 2003, Yahoo has bars for USDJPY alone, so the sleeves are mostly in bills, which count in the deflated Sharpe ratio (#1353).
- Its costs are 49% of capital over the 30 years, and 36% of its Sharpe ratio before costs, over Carver's limit of a third.

Half confirmed. The styles diversify each other: negative correlations, a Sharpe ratio above each sleeve's, and half the drawdown. But diversifying three weak sleeves did not make a premium: from 2004 the mix earned less than bills after costs. The candidate label rests on the bill rate and on the years before the pairs list.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/portfolios/fx-carry-value-momentum.json`) has a DSR of 0.720, against 0.998 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.11 to +0.06, the maximum drawdown from 15% to 15%, and the turnover from 2.07% to 1.91% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.53% | +2.51% |
| Sharpe ratio, net | +0.064 | +0.061 |
| Maximum drawdown | -14.8% | -14.8% |
| Costs, of capital | 18.2% | 19.0% |
| Deflated Sharpe ratio | 0.638 | 0.632 |

The verdict does not change.
