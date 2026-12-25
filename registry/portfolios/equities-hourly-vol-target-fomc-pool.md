# SPY at an hourly volatility target, filled up before the Fed, in one shared pool

Draw `draw-1225075336`: an explore draw for an hourly portfolio in the equities market. This thesis was written before any test of this unit.

## Why these members

The draw suggested six strategies and the weighting `shrunk_min_variance`. None of the six is an hourly equities rule: they hold commodity funds, coins, S&P 100 stocks each day, gold, and Kalshi contracts. So this unit uses none of them.

It does not use `shrunk_min_variance` either. That rule gives a sleeve with no spread in its window the weight 0, and it gives the whole book to the sleeve with the lowest variance. A rule that is in bills on 97% of the bars would then take or lose the book by its clock, which is what failed in `equities-hourly-clock-hrp` and `commodities-hourly-minvar`.

The four earlier hourly equities portfolios are one family, and all four are rejected. Each held overnight and last-half-hour rules that earn less than bills after costs. This unit holds none of those rules. Its two members are hourly equities rules that no hourly equities portfolio has held: `spy-vol-target-hourly` and `pre-fomc-drift-hourly`.

**Hindsight.** I read both members' records before this thesis. Each is a candidate with a positive Sharpe ratio over bills, and I chose them with that known. So the result is in sample. I had not computed SPY's idle share in the windows before the Fed, nor any return of the two together.

## The claim

`spy-vol-target-hourly` leaves part of the book in bills when stocks are turbulent. `pre-fomc-drift-hourly` needs the book for less than a day, eight times a year. In a shared pool, the second rule uses the capital that the first one leaves idle. The claim is that the pool's Sharpe ratio over bills, after costs, is higher than `spy-vol-target-hourly`'s alone on the same bars, and that its maximum drawdown is at most 2 percentage points deeper.

## The mechanism

- **The volatility target.** Equity volatility rises after losses, and the expected return does not rise with it. So a holding scaled by the inverse of recent volatility takes less risk when each unit of it pays least.
- **The exception before the Fed.** The day before a scheduled FOMC statement is a time when the expected return is known to be higher than on other days, with about the same volatility (1.2% for each window in Lucca and Moench's sample). So a rule that cuts stocks because risk pays badly should not cut them in that window.
- **The pool.** When the window is shut, the pool holds the volatility target's share of SPY. When it is open, the FOMC rule asks for the whole book. The requests then sum to more than 1, and the pool scales them to 1. Both hold SPY, so the pool holds SPY with the whole book. It is never levered.
- **When it matters.** The FOMC rule adds only what the volatility target left idle. That is most in turbulent spells. My own hypothesis is that the premium before the statement is at least as large then, because investors have more to fear from the decision. Our review of the paper does not say this, so the test must show it.

Who loses: the investors who sell or stay out of stocks before a scheduled decision, and the holders who keep a constant exposure through a volatility spike.

## The sources

- Harvey et al. (2018), *The Impact of Volatility Targeting*, reviewed in `docs/literature/impact-of-volatility-targeting.md`. Its sample ends in 2017.
- Lucca and Moench (2015), *The Pre-FOMC Announcement Drift*, reviewed in `docs/literature/pre-fomc-drift.md`. Its intraday sample ends on 2011-03-31.
- The two members' own specs and write-ups, and the shared pool's rule (`registry/README.md`, *Portfolios*).

Each member's spec gives its `source` and dates. No source tests the two together, so the portfolio names none.

## What the dependency graph says

The rule rests on no edge from the graph, and there is no ticker report for `SPY` in `docs/tickers/`. Neither member reads a series that the graph links to SPY: one reads SPY's own volatility, and the other a calendar.

## The exact rule

- Strategies: `spy-vol-target-hourly` (SPY at the share that gives 12% volatility a year on its last 35 hourly bars, at most 1, with a 25% buffer) and `pre-fomc-drift-hourly` (SPY from 15:30 New York time on the day before each scheduled FOMC statement to 13:30 on its day). Their parameters do not change.
- Weighting: `shared_pool`, with no cap and no buffer of its own.
- Tickers: SPY alone, on Alpha Vantage's hourly bars. Orders net across the two members.
- Costs: Interactive Brokers' US stock fees and SPY's quoted spread. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default, 1/N of the members' tickers, which is SPY bought and held.

## The result expected, and what refutes it

From the members' records, the volatility target holds 79% of SPY on average, so about 21% is idle. The FOMC rule's windows earned about 20 bp each over bills. Eight windows a year on 21% of the book add about 0.3% a year. If more is idle in turbulent spells and the drift is larger then, the gain is a little more.

Expected: a Sharpe ratio over bills about 0.03 above `spy-vol-target-hourly`'s +0.44, with nearly the same drawdown. The verdict expected is candidate. A mean excess over SPY after costs and tax is not expected, because the pool holds less than the whole of SPY on most days.

Refuted if:

1. the pool's Sharpe ratio over bills is at or below `spy-vol-target-hourly`'s on the same bars, or
2. its maximum drawdown is more than 2 percentage points deeper.

The mechanism is refuted if the capital that the pool adds in the windows earned less for each unit than the FOMC rule's own mean window. Then the drift is not at least as large when the volatility target has cut its share.
