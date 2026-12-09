# Gold against silver from a stretch of their ratio to its return to the mean, hourly

Draw `draw-1209034053`: a revise draw of `gold-silver-ratio-hourly`, an hourly strategy in the commodities market. This thesis was written before any test of this rule.

## The claim

When the gold-to-silver ratio stretches more than two standard deviations from its recent mean, it returns most of the way to that mean over the next days. So open the pair at the stretch and keep it until the ratio is back at its mean. That earns more from each trade than the earlier rule did, and it trades much less often. The pair earns more than bills after costs.

## What failed in the unit that it revises

`gold-silver-ratio-hourly` holds the pair only while the ratio is more than two standard deviations out. Its first test, on 2024 to 2026, looked good. Its record now reads 20 years of hourly bars, from 2006 to 2026 (#1360), and there it fails:

- It lost 5.2% a year, with a Sharpe ratio of −1.44 and a drawdown of 74%.
- It was in the pair 15% of the hours, and it turned over 4.3% of capital an hour, about 75 times its capital a year.
- Costs took 743% of the Sharpe ratio before costs. So the rule earned a little before costs, and the costs were many times larger.

The fault is in the exit. The rule opens and closes at the same line. A ratio that moves around two standard deviations opens and closes the pair again and again, and each time it pays both legs' spreads. It also leaves as soon as the ratio comes back inside the line, so it gives up most of the reversal that it is paid for.

Gatev, Goetzmann and Rouwenhorst don't close there. They open at two standard deviations, and close at the next crossing of the two prices. This revision does the same: it opens at the stretch and closes at the mean.

## The mechanism

The mechanism is the same as in the unit that it revises. A large order in one metal moves its price against the other's, and traders who take the other side are paid when the ratio comes back. The losers are the hurried traders whose orders stretch the ratio. If that pressure fades over days and not in one hour, most of the pay is between the line and the mean. The earlier rule wasn't in the market for that part.

The risk is also the same. A stretch that comes from news about silver or gold alone has no reason to reverse, and this rule stays in it for longer.

## The sources

- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md` from the NBER working paper of 1999, whose sample ends in 1997. They open a pair at a divergence of two standard deviations, and close it at the next crossing or at the end of the trading period. They use daily prices of stocks, not metals and not hours.

The failure above was seen on the same data that this rule is tested on. So this is a second trial in the family, and its deflated Sharpe ratio counts both.

## The exact rule

- Tickers: GLD and SLV, hourly bars.
- Signal: the z-score over the last `window: 140` hourly bars (about four weeks) of the gold-to-silver ratio, with opposite signs on the two legs. This is the signal of the unit that it revises.
- Open: when the z-score is more than `open: 2` from 0, hold the cheap metal long and the dear one short, in equal halves.
- Close: when the z-score reaches `close: 0` or changes sign.
- Time limit: close when the last bar past the opening line is `hold: 140` or more bars ago. So a stretch that neither grows nor reverses is dropped after about four weeks.
- Otherwise bills.
- Benchmark: the default, the two held long.

No parameter is fitted. The window and the opening line are the earlier unit's. The closing line is the source's. The time limit is the signal's own window.

The grammar can't say this yet, because a rule has no memory of whether the pair is open. So a new operator, `band(of, open, close, window)`, lands first in its own PR. It finds the state from past bars alone.

## The result expected, and what refutes it

Expected: turnover is less than half of the earlier unit's 4.3% an hour. The mean return over bills before costs is positive, and it is still positive after costs.

Refuted if the mean return over bills after costs is at or below zero, or if the deflated Sharpe ratio is below the harness's level of 0.95. If the loss is there before costs too, then the stretch doesn't reverse, and no change to the exit can repair the rule.
