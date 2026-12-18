# Hourly volatility-managed crypto and a real-yield gate, in one shared pool

Draw `draw-1210222909`: an explore draw for an hourly portfolio in the crypto market. Its suggestions named `crypto-real-yield-or-trend` and the `shared_pool` weighting. No portfolio in the registry used `shared_pool` before this one. This thesis was written before any test, and committed with the draw's claim (commit `21729109`, PR #2610).

## Why it is tested now

The harness refused this pairing before it computed any return: one run kept one price series for each ticker, so it could not hold an hourly member and a monthly member of the same coins. The draw was rewritten with no result seen, as `crypto-hourly-vol-rebound-pool`, and that portfolio's write-up promised this pairing as a new trial once the harness could run it. #2614 lets one run hold both. The portfolio is priced on the coins' hourly bars, and each member reads its own bars: the hourly member the hourly bars, and the monthly member the daily bars, as in its own backtest. The thesis below is the text of that first commit. Only this note and the result were added after it.

## The claim

`crypto-vol-managed-hourly` never uses all its capital: it scales BTC-USD and ETH-USD down to 40% volatility a year, so in most hours it holds less than the full book, and the rest earns bills. `crypto-real-yield-or-trend` holds the full book in the two coins, except in months when the real yield rises and a coin's own trend is down. In a shared pool, each member asks for the gross exposure of its targets now, and gets it when the requests fit in a book of 1. When they do not fit, each request is scaled down pro rata (`portfolio_weights.shared_pool`). So the capital that the volatility target leaves idle goes to the real-yield sleeve when it is in the market, and the volatility target alone sets the risk when the real-yield sleeve is in bills.

The claim is that this pool earns a higher net Sharpe ratio over bills than `crypto-vol-managed-hourly` alone, with a drawdown smaller than `crypto-real-yield-or-trend`'s.

## The mechanism

- **Volatility management.** Crypto's volatility clusters, and a high-volatility week is followed by more of the same with no higher return (Moreira and Muir, 2017, the source of `crypto-vol-managed-hourly`). So scaling down when the coins are wild cuts risk more than return.
- **A macro and trend gate.** The real-yield sleeve steps aside only when a rising 10-year TIPS yield (`DFII10`) and a coin's own down trend agree. It is out of the market in few months, but those months include the 2018 and 2022 bear markets.
- **The pool.** When the volatility is low, the hourly sleeve asks for nearly the full book, and the two sleeves share it at about half each. When the volatility is high, the hourly sleeve asks for less, and the gated sleeve takes more of the book. When the gate is shut, only the volatility-managed sleeve holds the coins, at most at its 40% target. The pool is never levered: the requests are scaled so that they sum to 1 at most.

Who loses: holders who keep a full position in the coins through high-volatility weeks and through bear markets that a rising real yield confirms.

## The sources

- Moreira and Muir (2017), the source of `crypto-vol-managed-hourly`, whose spec gives its sample end (2015) and publication (2017). The pool itself has no `source`: no source tests this pool, so it has no sample end, publication date or "after the source" split.
- The two members' own write-ups (`registry/strategies/crypto-vol-managed-hourly.md`, `registry/strategies/crypto-real-yield-or-trend.md`). The members were chosen with their results known: the hourly sleeve is the only hourly crypto strategy whose verdict is not "rejected", and the real-yield sleeve was a suggestion of the draw. That is selection on the same sample, so the result is in sample.
- The shared pool rule (#1427) and its verdict notes in `docs/soundness.md` (#1535).

## What the dependency graph says

The latest build (2026-12-08) has BTC-USD, ETH-USD and `fred/DFII10` as members. No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`, so no edge into the coins has been read out. The thesis uses no edge from the graph. The real-yield gate comes from its member's own write-up, not from an edge.

## The exact rule

- Strategies: `crypto-vol-managed-hourly` (hourly, BTC-USD and ETH-USD by inverse 168-hour volatility, scaled down to 40% a year, with a 25% buffer) and `crypto-real-yield-or-trend` (monthly, a half of the book in each coin unless `DFII10` is above its value 126 daily values before and the coin is below its 304-day mean).
- Weighting: `shared_pool`, with no cap. The pool acts each hour, at its finest member's horizon. Each member's weight is its request over its demand, and trades are netted across the members before costs.
- Benchmark: as the harness sets it for a portfolio; the Sharpe ratio is read over bills.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills above `crypto-vol-managed-hourly`'s over the same span, and a maximum drawdown below `crypto-real-yield-or-trend`'s, with costs that take less than a third of the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below `crypto-vol-managed-hourly`'s over the same span. Then the idle capital added only risk. A drawdown at or above `crypto-real-yield-or-trend`'s also refutes the risk half of the claim. Both members hold the same two coins, so in a sudden crash with low volatility before it, both may be in the market at its start.
