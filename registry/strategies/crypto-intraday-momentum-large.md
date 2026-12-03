# Intraday momentum in bitcoin and ether, on the UTC day, after a large first hour only

Draw `draw-1203014627`: a revise draw of `crypto-intraday-momentum-timed`, for an hourly strategy in the crypto market. `crypto-intraday-momentum-timed` stays published unchanged. This thesis was written before any test.

## What failed in `crypto-intraday-momentum-timed`

The rule traded every day, and the sign of the first UTC hour didn't predict the last hour: the return before costs wasn't positive. Costs then came to 76.1% of capital, from two fills a day at range-estimated spreads (#1175). Every member of the family (`crypto-intraday-momentum`, its `-timed` revision and the two New York members) failed the same way. A small first hour is mostly noise, so a rule that trades on every first hour pays full costs for a signal that is mostly noise.

## The claim

The first hour predicts the last hour only on days when the first hour moves a lot. Trade BTC-USD and ETH-USD in the last UTC hour only when the first UTC hour's return is more than two standard deviations from its recent mean. Then the rule has a positive return before costs, and it earns more than the two coins held long after costs, because it trades on far fewer days.

## The mechanism

Shen, Urquhart and Wang (2022) attribute bitcoin's intraday momentum to liquidity provision. The traders who take the other side of the early move are paid back near the day's end, when positions are closed or hedged. A large early move leaves more inventory to unwind than a small one, so the late pressure in its direction should be larger. Gao, Han, Li and Zhou (2018) find SPY's intraday momentum stronger on days of high volatility. Wen, Bouri, Xu and Zhao (2022) find that crypto's intraday momentum and reversal change when there are large intraday price jumps. Their full text couldn't be read, so this thesis doesn't say which way. The traders who lose to the rule are those who supply liquidity late on a large-move day against its direction.

## The sources

- Shen, D., Urquhart, A. and Wang, P. (2022). Bitcoin intraday time series momentum. *The Financial Review* 57(2), 319–344. The main source, as for the family. The summaries that were read give neither its sample end nor a publication day, so the spec gives the year only, as the family does.
- Wen, Z., Bouri, E., Xu, Y. and Zhao, Y. (2022). Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both. *The North American Journal of Economics and Finance* 62. doi:10.1016/j.najef.2022.101733. Only its abstract was read: bitcoin from 3 March 2013 to 31 May 2020, and the patterns "change in the presence of large intraday price jumps".
- Gao, Han, Li and Zhou (2018), reviewed in `docs/literature/market-intraday-momentum.md`.

**The threshold and the window are this unit's own choices**, not a source's.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Yahoo's hourly bars. Horizon: hourly. `family: crypto-intraday-momentum`.
- Score: the 00:00 to 01:00 UTC return, read at the 22:00 UTC bar: `return(lag(price, first), one)`, with `first: 21` and `one: 1`, as in `crypto-intraday-momentum-timed`.
- Gate: act only on the bar that starts at 22:00 UTC (`entry_start: 22`, `entry_end: 23`), and only when the z-score of that same hour's return over the last `month: 720` hourly returns (30 days) is above `large: 2` or below `large_low: -2`: `zscore(lag(return(price, one), first), month)`.
- Sizing: long if the score is above zero, short if below (`side: sign`), in equal shares. Bills otherwise.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: the rule trades on about one day in twenty for each coin, its return before costs is positive, and its mean excess over the benchmark after costs is above zero.

Refuted if the return before costs isn't positive, or the mean excess over 1/N of the two held long after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the rule trades on few days and the test has little power.
