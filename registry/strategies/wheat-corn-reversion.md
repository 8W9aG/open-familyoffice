# Wheat against corn: buy the grain that lagged its substitute

Draw `draw-1202094602`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** The grain that lagged its substitute over the year catches up, so buy the laggard and short the leader.
- **Rule:** Each week, hold the wheat or corn future with the lower 252-day return long and the other short, in equal halves.
- **Result:** Sharpe -0.08 against the benchmark's -0.14 from 2001 to 2026, with a drawdown of 53% against 85%; rejected.

## The claim

Wheat and corn are substitutes in animal feed, so their prices can't drift apart for long: when wheat gets dear against corn, feeders switch to corn, and the gap closes. So each week, hold the grain whose 12-month return trails the other's long and the leader short, in equal halves. The pair earns a positive return after costs, with little exposure to grain prices as a whole.

## The mechanism

Substitution in use ties the two prices: a wide wheat-over-corn premium draws wheat into feed and cuts corn demand, and the reverse. Relative-value traders who bet on the gap closing are paid for supplying liquidity when one market is pushed by its own news, such as a wheat crop failure. Gatev, Goetzmann and Rouwenhorst find that pairs of stocks whose prices moved together revert after they diverge. The ones who lose to the rule are those who chase the leader.

## The sources

- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md`. Their rule forms pairs over 12 months and opens a position only when the pair diverges by more than two standard deviations. This rule differs: it always holds the pair, sized by which grain lags.
- `docs/literature/commodity-futures-facts.md`, on commodity futures returns.

## The exact rule

- Tickers: ZW (Chicago wheat) and ZC (corn), Yahoo's continuous front-month futures.
- Horizon: weekly.
- Score: `difference(value(zero), return(price, window))`, minus the 252-bar return, so the laggard scores higher. With `side: long_short` and `top: holdings` (`holdings: 1`), the laggard is held long and the leader short, in equal halves at a gross of 1. The difference of the two 12-month returns is the 12-month change of their price ratio, so this is the wheat-to-corn ratio's reversal.
- Benchmark: the default, 1/N of the two held long.

The pairs paper's two-standard-deviation trigger can't be said here, since one score applies to both legs. The rule is always in the pair. Yahoo's continuous futures carry roll jumps (#464). Both contracts list the same months (H, K, N, U and Z), so their rolls fall near each other, though Yahoo doesn't state the days.

## The result expected, and what refutes it

Expected: a positive mean return after costs, with low correlation to the grains' own direction.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py wheat-corn-reversion`, on Yahoo's continuous ZW and ZC futures from 2000-07-18 to 2026-12-02 (6,628 periods), with idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.679 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over 1/N is −0.000098 a period.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| Total | +7.9% | +1.5% |
| A year | +0.3% | +0.1% |
| Volatility | 14.0% | 27.0% |
| Sharpe ratio | +0.09 | +0.14 |
| Max drawdown | −43.7% | −72.4% |

Mean gross exposure was 95.6%, and turnover 4.4% a period. Costs came to 235.6% of capital over 26 years, 88% of the Sharpe ratio before costs.

**The thesis did not hold.** Its refutations were a mean return after costs at or below zero, or a DSR under the level. The mean return is barely positive, below bills, and the DSR is under the level. Before costs the pair earned something, since costs take 88% of a positive Sharpe ratio, and it halved the grains' volatility and drawdown. So the ratio did revert a little, but not by enough to pay for holding a long and a short futures position at all times.

**The costs are likely overstated.** ZW's and ZC's spreads are range-estimated (#1175). Each roll costs two fills on each leg, and Yahoo's continuous series add the roll jumps to the returns (#464). A grain spread traded as one exchange spread order would likely cost less; this wasn't measured.

## What it did without

- **The pairs paper's trigger.** The rule is always in the pair, without a two-standard-deviation entry.
- **Quoted spreads and adjusted futures.** See #1175 and #464.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its sources are reviewed already.
