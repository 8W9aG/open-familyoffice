# Two calm-market currency filters and currency momentum, daily, under inverse volatility

Draw `draw-1204130043`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Currency momentum gains in the carry unwinds that two calm-market filters exit late, so an inverse-volatility mix beats its best sleeve.
- **Rule:** Hold `aud-calm-filter`, `yen-stress-exit` and `g10-fx-momentum-3m`, reweighted each day by inverse volatility over 252 daily returns.
- **Result:** Sharpe −0.22 against buy and hold's −0.23 from 1996 to 2026, with a drawdown of 31% against 32%; rejected.

## The claim

The registry's daily currency rules are risk-regime filters. Each one holds a risk-on currency position while the VIX is calm and steps out to bills in stress. They step out only after the VIX has risen, so they take the first loss of each carry unwind. Currency momentum gains in those unwinds, because it turns short a currency after it starts to fall. So a portfolio of two filters and one momentum rule, weighted by inverse volatility, has a higher net Sharpe ratio than its best sleeve, with a smaller drawdown.

## The mechanism

The Australian dollar and the dollar against the yen rise with risk appetite and fall when global volatility jumps and carry trades unwind. The filters earn that risk premium in calm spells. Their loss comes in the days between the start of a stress spell and the filter's exit. Momentum holds the other side in those spells: by the time a currency has fallen for some weeks, it is short. The filters' risk premium is paid by those who hedge or fund in the risk-on currency. Momentum's return is paid by those who are slow to move after a change in fundamentals. Each sleeve alone carries a risk that much of the other cancels. The ones who lose are the investors who hold the filters, or carry, alone through a crash.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", Journal of Finance, reviewed in `docs/literature/carry-fx-volatility.md`. Its data end in August 2009. High-rate currencies lose when global FX volatility jumps.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", Journal of Financial Economics, reviewed in `docs/literature/currency-momentum.md`. Its data end in January 2010. From July 2007 to June 2009, momentum gained while carry lost, and the two long-short portfolios have a correlation of 0.04. Among developed currencies alone, momentum's excess return is not significant.
- Ranaldo and Söderlind (2010), the safe-haven yen, as `yen-calm-filter` cites it.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## The exact rule

- Sleeves:
  - `aud-calm-filter`: daily, AUDUSD long while the 20-day mean of the VIX is below its median of the last 252 days, bills otherwise. Rejected alone.
  - `yen-stress-exit`: daily, USDJPY long unless the 20-day mean of the VIX is more than one standard deviation above its mean of the last 252 days, bills then. It is the member of the `yen-calm-filter` family with the highest deflated Sharpe ratio, and the only member of that family here, so the portfolio doesn't hold one bet twice. Rejected alone.
  - `g10-fx-momentum-3m`: monthly, the sign of each of seven dollar pairs' three-month returns. The draw suggested it. Rejected alone.
- Left out: `fx-month-end-equity-hedge`, the other daily currency rule. It is in the market about 5% of days, so its volatility is low and inverse volatility would give it a large share of capital that it does not use.
- Weighting: `inverse_volatility`, the draw's weighting, over a trailing window of 252 daily returns, with orders netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than each filter's, and a negative daily correlation between momentum and each filter in the stress spells.

Refuted if the net Sharpe ratio is at or below the best sleeve's, or momentum's daily correlation with the filters is not below 0, or the deflated Sharpe ratio is below the harness's level.

## The result

The harness says **rejected**, and the run is ruined: it lost all its capital on 2025-12-09. The run covers 1996-11-01 to 2026-12-03, 7,821 daily periods. Each pair earns its carry, and each order pays IBKR's FX commission, with its $2 minimum, and the spread.

| Metric | Portfolio, net | Buy and hold |
| --- | --- | --- |
| A year | −100% | +4.6% |
| Volatility | 25.7% | 11.6% |
| Sharpe ratio | −1.34 | +0.25 |
| Max drawdown | −100% | −34.3% |

- The deflated Sharpe ratio is 0.000, StepM does not reject zero alpha, and the mean excess over the benchmark is −0.14% a day. Turnover is 10.4% a day, against 1.5% to 2.9% for each sleeve alone. Costs take 711% of the Sharpe ratio before costs.
- **Costs ruin it, not the sleeves.** Each sleeve alone ends with more than it started with: `aud-calm-filter` ×1.38, `g10-fx-momentum-3m` ×1.67 and `yen-stress-exit` ×2.97. The portfolio reweights every day, so it sends a small order on each of up to seven pairs each day, and each order pays at least $2. From 2012 to 2020 the portfolio trails its sleeves' fixed-weight mix by about 14% a year. As the capital falls, the fixed $2 is a larger share of it, so the loss speeds up to the end. #1640 proposes a no-trade band, and its thread now has this run as evidence for a band on a portfolio's netted orders.
- **The thesis fails without costs too.** The sleeves' own daily returns, at the run's final weights (8% `aud-calm-filter`, 61% `g10-fx-momentum-3m`, 31% `yen-stress-exit`), give the mix's Sharpe ratio over bills. It assumes no reweighting:

  | From | Mix, final weights | Equal mix | `aud-calm-filter` | `g10-fx-momentum-3m` | `yen-stress-exit` |
  | --- | --- | --- | --- | --- | --- |
  | 1996 | +0.05 | +0.03 | −0.17 | −0.04 | +0.19 |
  | 2006-06, when AUDUSD starts | −0.00 | +0.00 | −0.22 | −0.21 | +0.34 |

  The mix's Sharpe ratio is below `yen-stress-exit`'s alone, so the claim is refuted. Only its drawdown held: −15% from 1996, against −43% for `aud-calm-filter` and −24% for `yen-stress-exit`.
- **The mechanism holds only in part.** From August 2008 to March 2009, `aud-calm-filter` lost 8.5% and momentum gained 4.3%. Their daily correlation over bills was −0.11, and momentum's with `yen-stress-exit` was −0.06. Over all days from June 2006, momentum's correlations with the filters were +0.12 and +0.02, not below 0. In 2011 and in the Covid crash, the filters were mostly in bills, so momentum had no loss to offset. `yen-stress-exit` earned the mix's return almost alone. Inverse volatility gave it 31% and gave momentum 61%.

## What it did without

- The portfolio grammar has no no-trade band and no rebalance calendar, so a daily inverse-volatility portfolio trades each day (#1640).
- A portfolio spec has no `source` field, so the run has no split at the sources' sample ends.
- The run had no carry rate for USDJPY in 1,414 of its 7,528 held days, before the rate was known (#1081).

## Literature

No new issue. Both Menkhoff, Sarno, Schmeling and Schrimpf papers are reviewed in `docs/literature/`, and Ranaldo and Söderlind (2010) is #1082.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from −0.59 to −0.20, the maximum drawdown from 59% to 30%, and the turnover from 10.91% to 3.22% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from −0.20 to −0.21, the maximum drawdown from 30% to 31%, and the turnover from 3.22% to 3.06% a period. The verdict stays "rejected". The line "Result" above gives the new numbers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.62% | +0.58% |
| Sharpe ratio, net | -0.215 | -0.221 |
| Maximum drawdown | -30.6% | -31.4% |
| Costs, of capital | 96.4% | 97.6% |
| Deflated Sharpe ratio | 0.119 | 0.112 |

The verdict does not change.
