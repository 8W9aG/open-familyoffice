# Intraday momentum in bitcoin and ether, held through the New York afternoon

## What failed in `crypto-intraday-momentum-ny-timed`

The family has five trials (`crypto-intraday-momentum`, `-timed`, `-large`, `-ny` and `-ny-timed`), and each was rejected. Each held a coin for one hour a day, so each day paid a full round trip for one hour of exposure. In `crypto-intraday-momentum-ny-timed`, the costs came to 72.4% of capital over two years, and the harness reported a return before costs that wasn't positive. One hour is a short time for a small drift to show above the noise and the costs.

This revision changes the hold, not the signal. It reads the same 09:00 to 10:00 New York return. It holds that direction for five hours, from 11:00 to 16:00 New York time, in place of one hour. The book still trades one round trip a day, so the cost per hour held falls to a fifth.

## The claim

The direction of bitcoin's and ether's first New York hour continues through the New York afternoon. Held from 11:00 to 16:00, it earns more than bills after costs.

## The mechanism

Shen, Urquhart and Wang (2022) find that bitcoin's first active session predicts its last, from liquidity provision and the unwind of inventory late in the session. Gao, Han, Li and Zhou (2018, `docs/literature/market-intraday-momentum.md`) find the same in US stocks, and explain it by slow traders and late-informed traders who trade in the direction of the morning's news. In crypto since 2024, much institutional flow comes through the US spot ETFs and CME futures, which trade in the New York session. If the morning's news reaches these traders over the afternoon, the drift is spread over the session, not only its last hour. A longer hold collects more of it for each round trip. The traders who lose are the liquidity providers who sell into the afternoon's flow, and the traders who trade against the morning's move.

## The sources

- Shen, D., Urquhart, A., & Wang, P. (2022). Bitcoin intraday time series momentum. *The Financial Review*, 57(2), 319–344. The family's main source. Its sample end and its publication date aren't recorded in the repo, so the spec gives `published: 2022`, as the family's specs do. Tracked in #1210.
- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics*, 129(2), 394–414. Reviewed in `docs/literature/market-intraday-momentum.md`.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD. The dependency graph is built on daily closes, so it has no edge between hours of one day. The rule uses no graph edge.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Yahoo's hourly bars. Horizon: hourly. Benchmark: cash.
- Parameters: `one: 1`, `zero: 0`, `signal_start: 10`, `signal_end: 11`, `hold: 5`, `entry_start: 10`, `entry_end: 15`.
- A rule that acts at the 10:00 New York bar reads the closed bars to 10:00, so `return(price, one)` there is the 09:00 to 10:00 return. Mark that bar `up` when this return is above 0 and `down` when it is below 0.
- Score: the count of `up` bars less the count of `down` bars over the last `hold` bars. From the 10:00 bar to the 14:00 bar, the window holds the day's 10:00 bar and no other, so the score is +1 or −1 by the sign of the 09:00 to 10:00 return.
- When: `clock(America/New_York)` is at least 10 and below 15. The decisions at 10:00 to 14:00 fill at 11:00 to 15:00, so the book holds from 11:00 to 16:00.
- Sizing: `weights: equal`, `side: sign`. A coin with a score of 0 isn't held. Bills otherwise.
- `family: crypto-intraday-momentum`. The values come from the session's hours, with no tuning.

## The result expected, and what refutes it

Expected: a mean return before costs above zero on the held hours, and a mean excess over bills after costs above zero.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power either way.
