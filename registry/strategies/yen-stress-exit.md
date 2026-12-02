# Long USDJPY except in high-stress spells

Draw `draw-1202194432`: a revision draw for a daily strategy in the fx market, revising `yen-calm-filter`. This thesis was written before any test.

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
