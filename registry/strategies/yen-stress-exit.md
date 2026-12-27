# Long USDJPY except in high-stress spells

Draw `draw-1202194432`: a revision draw for a daily strategy in the fx market, revising `yen-calm-filter`. This thesis was written before any test.

## In brief

- **Claim:** Holding USDJPY except in high-stress spells beats holding it always.
- **Rule:** Each day, hold USDJPY while the z-score of the 20-day mean VIX over 252 days is below 1.0, else bills.
- **Result:** Sharpe +0.24 against USDJPY's +0.28 from 1996 to 2026, with a drawdown of 23% against 34%; rejected.

## What failed in `yen-calm-filter` and `yen-calm-filter-smoothed`

Both hold USDJPY long while the VIX is below its 252-day median, and bills otherwise. The root traded on every crossing, and costs took more than its whole Sharpe ratio. The smoothed revision used the 20-day mean of the VIX, which cut costs to a quarter of its Sharpe ratio, but it still trailed USDJPY held. On the harness's current basis, a year's Sharpe ratio over the bill rate (#1455), it records -0.01 against 0.23 for USDJPY held. Both are out of the market about half the time. Long USDJPY earns the dollar's rate over the yen's in most years, so each day out gives up carry, and a median exit leaves on ordinary days, not only in stress.

## The claim

Carry trades crash in the rare spells when risk jumps, not whenever the VIX is above its median. So stay long USDJPY except when the 20-day mean of the VIX is more than one standard deviation above its mean over the last 252 days, roughly its top sixth. This keeps the carry on most days, steps aside in the crashes of 2008 and 2020, and has a net Sharpe ratio above USDJPY held.

## The mechanism

The yen is a funding currency: in a risk jump, carry traders who borrowed in yen buy it back, and USDJPY falls fast (Ranaldo and Söderlind 2010; Menkhoff, Sarno, Schmeling and Schrimpf 2012). Those spells are few and come with a VIX far above its normal level. On ordinary days the dollar's higher rate pays the holder. The ones who lose are carry holders who stay in through the unwinds, and those who leave too often and miss the carry.

## The sources

- Ranaldo and Söderlind (2010), as in the root: the yen gains when US stocks fall and volatility rises.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: carry losses come when global FX volatility rises.
- `yen-calm-filter`, `yen-calm-filter-smoothed`: the family's two earlier trials.

## The exact rule

- Ticker: USDJPY, with its quoted spread, its carry (#1081) and IBKR's FX commission (#1189).
- Horizon: daily.
- Hold while `zscore(mean(series(fred.VIXCLS), smooth), window) < $high`, with `smooth: 20`, `window: 252` and `high: 1.0`; bills otherwise.
- Sizing: the whole book long USDJPY while the signal holds.
- Benchmark: the default, USDJPY bought and held.
- Family: `yen-calm-filter`. This is trial 3, so the root and the smoothed revision are rerun beside it.

## The result expected, and what refutes it

Expected: in the market about 80% of the time, a smaller drawdown than USDJPY held's, and a net Sharpe ratio above it.

Refuted if the net Sharpe ratio is at or below USDJPY held's, or the deflated Sharpe ratio, over the family's 3 trials, is below the harness's level.

## The result

Rejected. Run on Yahoo's daily USDJPY from 1996 to 2026, with the VIX from FRED's vintages, the pair's carry, its quoted spread, IBKR's FX commission, idle cash at the bill rate and UK tax. The two earlier trials were rerun beside it, so all three are judged over the family's 3 trials. Sharpe ratios are a year's and over the bill rate (#1455).

| Metric | This revision | `yen-calm-filter-smoothed` | `yen-calm-filter` | USDJPY bought and held |
| --- | --- | --- | --- | --- |
| A year | +3.7% | +2.0% | -0.0% | +3.8% |
| Sharpe ratio, over bills | +0.20 | -0.01 | -0.29 | +0.23 |
| Max drawdown | -23.5% | -26.4% | -50.1% | -23.5% |
| Time in market | 78.3% | 52.5% | 54.0% | — |
| Costs, as a share of capital | 32.2% | 31.8% | 87.8% | — |
| Deflated Sharpe ratio, 3 trials | 0.932 | 0.746 | 0.203 | — |

- StepM doesn't reject a zero alpha, and the mean excess over the benchmark is -0.000004 a period, close to 0.
- **The claim's first half held.** Exiting only in high stress kept it in the market 78% of the time, as expected, and lifted the Sharpe ratio over bills from -0.01 to 0.20, the family's best. It made 1% in 2008, when the benchmark lost 8%.
- **Its second half did not.** 0.20 is below USDJPY's 0.23, and its drawdown is no smaller: -23.5% from April 2009 to February 2012, while the yen rose; how much of that span the rule was in the market was not measured.
- **The benchmark's exposure decays** (#1459). Buy and hold of a pair never trades again, and a pair posts no capital, so as the book earns bills and carry, USDJPY's share of it falls: about 0.97 of the book in 1997, 0.55 by 2008 and 0.48 by 2025. So the benchmark's "A year" and drawdown are those of a book half in cash, and the excess check compares the rule with it. Its Sharpe ratio over bills is close to a full position's, so the comparison of Sharpe ratios above still stands. The verdict fails on the deflated Sharpe ratio, which doesn't use the benchmark.

Refuted. A rarer exit keeps more of the carry and makes the family's best trial, but it doesn't beat holding the pair, and with 3 trials its deflated Sharpe ratio is 0.932, under 0.95.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.07% | +4.07% |
| Sharpe ratio, net | +0.244 | +0.243 |
| Maximum drawdown | -23.0% | -23.0% |
| Costs, of capital | 18.7% | 19.0% |
| Deflated Sharpe ratio | 0.749 | 0.745 |

The verdict does not change.
