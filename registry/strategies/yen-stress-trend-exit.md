# Long USDJPY except in high-stress spells or a falling year

Draw `draw-1204091222`: a revision draw for a daily strategy in the fx market, revising `yen-stress-exit`. This thesis was written before any test.

## In brief

- **Claim:** Holding USDJPY except in VIX stress spells or a falling year beats holding it always.
- **Rule:** Each day, hold USDJPY while the 20-day mean VIX's 252-day z-score is below 1.0 and USDJPY is above its level of 252 days before, else bills.
- **Result:** Sharpe +0.23 against USDJPY's +0.25 from 1997 to 2026, with a drawdown of 16% against 34%; rejected.

## What failed in `yen-stress-exit`

It holds USDJPY long unless the 20-day mean of the VIX is more than one standard deviation above its 252-day mean. It was in the market 78% of the time and made the family's best Sharpe ratio, but it trailed USDJPY held, and its drawdown was no smaller. The drawdown, -23.5% from April 2009 to February 2012, came while the yen rose slowly in calm markets after the crisis. A VIX exit can't see that: the VIX fell back below its stress level in 2009, while USDJPY went on falling for three years. So the revision must also leave in a slow yen rise, not only in a stress spike.

## The claim

Hold USDJPY long while the VIX is not in a stress spell, as `yen-stress-exit` does, and also while USDJPY is above its level of 252 trading days before. Each day out in a falling year gives up the carry, but a falling year loses more than the carry pays. So the rule keeps the carry in most years, steps aside in the crash spells and in the slow yen rises of 2009–2012, and has a net Sharpe ratio above USDJPY held.

## The mechanism

- In a risk jump, carry traders who borrowed in yen buy it back, and USDJPY falls fast (Ranaldo and Söderlind 2010; Menkhoff, Sarno, Schmeling and Schrimpf 2012). The VIX exit covers these.
- A currency's past 12 months' excess return predicts its next month's (Moskowitz, Ooi and Pedersen 2012, `docs/literature/time-series-momentum.md`). Slow yen rises, such as Japan's investors repatriating or rate gaps narrowing, run for months, so a 12-month trend exit covers them.
- The ones who lose are carry holders who stay in through a year-long yen rise, and the yen's buyers who sell it back late.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2): the main source of the trend exit. Its sample ends in 2009, and it was published in 2012, as `docs/literature/time-series-momentum.md` records.
- Ranaldo and Söderlind (2010), and Menkhoff, Sarno, Schmeling and Schrimpf (2012), `docs/literature/carry-fx-volatility.md`: the stress exit, as in `yen-stress-exit`.
- `yen-calm-filter`, `yen-calm-filter-smoothed`, `yen-stress-exit`: the family's three earlier trials.

## The exact rule

- Ticker: USDJPY, with its quoted spread, its carry (#1081) and IBKR's FX commission (#1189).
- Horizon: daily.
- Hold while `zscore(mean(series(fred.VIXCLS), smooth), window) < $high and return(price, trend) > $zero`, with `smooth: 20`, `window: 252`, `high: 1.0`, `trend: 252` and `zero: 0`; bills otherwise.
- Sizing: the whole book long USDJPY while the signal holds.
- Benchmark: the default, USDJPY bought and held.
- Family: `yen-calm-filter`. This is trial 4, so the three earlier trials are rerun beside it.

## The result expected, and what refutes it

Expected: in the market about 55% to 65% of the time, a drawdown smaller than USDJPY held's and `yen-stress-exit`'s, and a net Sharpe ratio above USDJPY held's.

Refuted if the net Sharpe ratio is at or below USDJPY held's, or the deflated Sharpe ratio, over the family's 4 trials, is below the harness's level.

## The result

Rejected. Run on Yahoo's daily USDJPY from November 1997 to December 2026, with the VIX from FRED's vintages, the pair's carry, its quoted spread, IBKR's FX commission, idle cash at the bill rate and UK tax. The 252-day trend needs a year of prices, so the test starts a year after the earlier trials'. The three earlier trials were rerun beside it, so all four are judged over the family's 4 trials. Sharpe ratios are a year's and over the bill rate (#1455).

| Metric | This revision | `yen-stress-exit` | USDJPY bought and held |
| --- | --- | --- | --- |
| A year | +2.8% | +3.7% | +4.3% |
| Sharpe ratio, over bills | +0.12 | +0.20 | +0.23 |
| Max drawdown | -25.5% | -23.5% | -34.4% |
| Time in market | 42.3% | 78.3% | — |
| Costs, as a share of capital | 57.6% | 32.2% | — |
| Deflated Sharpe ratio, 4 trials | 0.286 | 0.437 | — |

- StepM doesn't reject a zero alpha, and the mean excess over the benchmark is -0.000079 a period.
- Costs take 29% of its Sharpe ratio before costs, within Carver's limit of a third. As a share of capital they are 57.6%, against `yen-stress-exit`'s 32.2%, so the trend exit adds trades.
- **After the source.** Before Moskowitz, Ooi and Pedersen's sample end, 2009-12-31, it had a Sharpe ratio of +0.70 against USDJPY's +0.20. After it, +0.36 against +0.68. So the trend exit helped in the years that the source covers, and cost money after them. Which spells after 2009 cost the most was not measured.
- **The thesis did not hold.** It was in the market 42% of the time, below the 55% to 65% expected. Its drawdown, -25.5%, is larger than `yen-stress-exit`'s, not smaller. Its Sharpe ratio fell from +0.20 to +0.12, below USDJPY held's +0.23. The days out in a falling year gave up more carry than they saved.
- The earlier trials' verdicts did not change: all four are rejected.

## What it had to do without

- The trend reads the spot price, not the pair's return with its carry. Moskowitz, Ooi and Pedersen use the excess return, which includes the carry. Long USDJPY's carry is positive in most years, so a spot trend says "falling" more often than a carry-inclusive trend, and the rule is out more than the source's rule would be.
- No carry is earned in 470 of the 3,191 held days, because the harness has no rate known yet for those days (#1081).

No literature issues were opened: `docs/literature/time-series-momentum.md` and `docs/literature/carry-fx-volatility.md` cover the sources, and #1082 covers Ranaldo and Söderlind (2010).

Refuted. Adding a 12-month trend exit to the stress exit takes USDJPY out of the market for more than half the days, and loses more carry than it saves. Its deflated Sharpe ratio over 4 trials is 0.286, under 0.95.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.50% | +3.48% |
| Sharpe ratio, net | +0.230 | +0.227 |
| Maximum drawdown | -15.7% | -15.9% |
| Costs, of capital | 20.6% | 21.5% |
| Deflated Sharpe ratio | 0.728 | 0.720 |

The verdict does not change.
