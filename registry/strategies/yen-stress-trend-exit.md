# Long USDJPY except in high-stress spells or a falling year

Draw `draw-1204091222`: a revision draw for a daily strategy in the fx market, revising `yen-stress-exit`. This thesis was written before any test.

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
