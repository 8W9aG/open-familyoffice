# Hourly volatility-managed crypto and a real-yield gate, in one shared pool

Draw `draw-1210222909`: an explore draw for an hourly portfolio in the crypto market. Its suggestions named `crypto-real-yield-or-trend` and the `shared_pool` weighting. No portfolio in the registry used `shared_pool` before this one. This thesis was written before any test, and committed with the draw's claim (commit `21729109`, PR #2610).

## In brief

- **Claim:** In a shared pool, a monthly real-yield gate takes the capital that an hourly volatility target leaves idle, and lifts the Sharpe ratio above the volatility sleeve's.
- **Rule:** Each hour, `crypto-vol-managed-hourly` and `crypto-real-yield-or-trend` each get the gross exposure they ask for, scaled down pro rata when the requests sum to more than 1.
- **Result:** Sharpe +0.95 against buy and hold's +0.98 from 2015 to 2026, with a drawdown of 85.9% against 91%; candidate.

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

## The result

The test: one run of `portfolios.evaluated_portfolio` through `scripts/backtest_portfolios.py`'s `run_all`, on Coinbase Exchange's hourly bars from 2015-01-01 to 2026-12-18 (104,875 hours). The monthly member read the coins' daily bars, and the portfolio was priced on the hourly bars (#2614). Idle cash earns FRED's three-month bill rate (`DTB3`), +2.2% a year over the span, and the result is before UK tax. The members' columns are each member alone on the same market and the same hours, from the record's `members` series, with the Sharpe ratio over bills.

**Verdict label of the first run: rejected.** The deflated Sharpe ratio is 0.449 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000090 an hour. The maximum drawdown, 99.8%, is over the cap of 50%. The pool-candidate check fails too: the exposure-matched null gives p = 1.000.

| Metric | Pool, net | `crypto-vol-managed-hourly` | `crypto-real-yield-or-trend` | BTC-USD and ETH-USD held |
| --- | --- | --- | --- | --- |
| A year | −20.1% | +30.9% | +54.2% | +56.5% |
| Volatility | 66.5% | 42.5% | 61.8% | 82.8% |
| Sharpe ratio | −0.04 | +0.80 | +0.98 | +0.98 |
| Max drawdown | −99.8% | −73.4% | −72.1% | −90.7% |

Each member alone on the pool's market agrees with its own backtest: +30.9% a year against +30.7% for the hourly member, and +54.2% against +60.3% for the monthly member, whose own record starts in June 2016.

The pool used 90.8% of the book on average: 52.3% for the volatility sleeve and 38.5% for the real-yield sleeve. The requests summed to more than 1 in 67% of hours, so the pool scaled them down then. Its turnover was 0.80% of the book an hour, about 70 times the book a year. Alone, the volatility sleeve trades about 8 times its book a year, and the real-yield sleeve about 2 times. The costs took 100% of the pool's Sharpe ratio before costs, over Carver's limit of a third.

**The thesis did not hold.** The net Sharpe ratio, −0.04, is far below the volatility sleeve's +0.80 over the same span. The drawdown, 99.8%, is above the real-yield sleeve's 72.1%, so the risk half of the claim fails too. The pool was ahead of both members only in 2017. It was behind both of them in each year from 2018 on.

The cause is the pro-rata scaling, not the members. The volatility sleeve asks for a new exposure each hour, as its trailing volatility moves. While the requests sum to more than 1, each change rescales the real-yield sleeve's holding too. So the monthly sleeve, which alone trades about twice a year, trades each hour inside the pool, and pays the coins' spread each time. The volatility sleeve's 25% buffer keeps its own holding still, but the scaling moves the whole book. The same fault sank `crypto-hourly-vol-rebound-pool`. A shared pool of two members whose requests often sum to more than 1 turns the slower member into an hourly trader.

## What the pool had to do without

- **A buffer on the pool.** The portfolio has no `buffer`, so each rescale is traded. A no-trade band on the scaled weights (#1640, and the band for sleeve sizes in #3506) could keep most of these trades out. That is a new trial, not a change to this one.
- **A slower member that decides at its own horizon.** Inside the pool, the monthly member computes its targets again each hour from the daily bars known then (#3552). Its gate changes only when a daily bar comes in, so this adds little of the turnover above. The scaling adds most of it.
- **Quoted spreads.** The coins' spreads are estimated from each hour's range (#1175).
- **No family field.** A portfolio spec has no `family` yet (#1554), so the deflated Sharpe ratio counts 1 trial. This pairing is the draw's first thesis, and `crypto-hourly-vol-rebound-pool` was its second.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from −0.04 to +0.04, the maximum drawdown from 99.8% to 99.7%, and the turnover from 0.80% to 0.77% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## The rerun after #3473

The runs above had a fault in the backtest. Inside the pool, the volatility sleeve compared its target with the pool's net weights, not with its own book (#3473). Those weights are scaled by the sleeve's share and summed with the other sleeve's weights, so the 25% buffer almost never kept a holding. The sleeve traded each hour. So the paragraph above that blames the pro-rata scaling is wrong: the buffer did not keep the sleeve's holding still. Now each buffered member buffers against its own book, drifted by its tickers' prices, as the tick does. Each member still decides at its own horizon (#3552). The rerun was made on 2026-12-19, as of the record's time and on the same data. Each member alone gives the same returns as before.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over 1 trial. StepM still doesn't reject a zero alpha. The mean excess over buy and hold after costs and tax is −0.000024 an hour. The maximum drawdown, 86.8%, is over the cap of 50%. The pool-candidate check still fails (p = 1.000).

| Metric | Pool, net (after #3473) | Pool, net (after #3552) | BTC-USD and ETH-USD held |
| --- | --- | --- | --- |
| A year | +45.5% | −16.2% | +56.5% |
| Volatility | 67.1% | 67.0% | 82.8% |
| Sharpe ratio | +0.89 | +0.04 | +0.98 |
| Max drawdown | −86.8% | −99.7% | −90.7% |

The turnover fell from 0.77% of the book an hour to 0.15%, about 13 times the book a year. The costs now take 18% of the Sharpe ratio before costs, within Carver's limit of a third. The pool used 91.4% of the book on average, as before.

**The thesis holds only in part.** The net Sharpe ratio, +0.89, is above the volatility sleeve's +0.80 alone over the same span, so the idle capital added some return for its risk. The drawdown, 86.8%, is still above the real-yield sleeve's 72.1%, so the risk half of the claim fails. The selection on the same sample, which *The sources* declares, still applies.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.89 to +0.98, the maximum drawdown from 87% to 86%, and the turnover from 0.15% to 0.09% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.
