# Hourly volatility-managed crypto and a crash-rebound sleeve, in one shared pool

Draw `draw-1210222909`: an explore draw for an hourly portfolio in the crypto market. Its suggestions named `crypto-real-yield-or-trend` and the `shared_pool` weighting. No portfolio in the registry used `shared_pool` before this one. This thesis was written before any test.

## A change before the test

The first thesis, committed with the claim, pooled `crypto-vol-managed-hourly` (hourly) with `crypto-real-yield-or-trend` (monthly) as `crypto-hourly-vol-real-yield-pool`. The harness refused to run it before it computed any return: `coinbase-exchange/BTC-USD is read as hourly and as daily bars, which one run can't mix yet (#840)`. One portfolio run keeps one price series for each ticker, so it can't hold an hourly member and a slower member that trade the same coin. #2614 asks for that. No other crypto member reads hourly bars of another coin, so every hourly crypto portfolio must hold only hourly members.

So, with no result seen, the thesis was rewritten with the only other hourly crypto sleeve that is idle most of the time, `crypto-hourly-shock-rebound`, under a new id. The other hourly crypto strategies are clock rules that trade each day, whose costs take their whole return. The pairing with the real-yield gate can be tested as a new trial in this family once #2614 is done.

## The claim

`crypto-vol-managed-hourly` never uses all its capital: it scales BTC-USD and ETH-USD down to 40% volatility a year, so in most hours it holds less than the full book, and the rest earns bills. `crypto-hourly-shock-rebound` holds the coins only in the 24 hours after an hourly crash (a return below −4 standard deviations of the last 720 hours), about 12% of hours. In a shared pool, each member asks for the gross exposure of its targets now, and gets it when the requests fit in a book of 1. When they do not fit, each request is scaled down pro rata (`portfolio_weights.shared_pool`).

The claim is that this pool earns a higher net Sharpe ratio over bills than `crypto-vol-managed-hourly` alone. The rebound sleeve takes the capital that the volatility target leaves idle in the day after a crash, and the trades of the two sleeves are netted before costs.

## The mechanism

- **Volatility management.** Crypto's volatility clusters, and a high-volatility week is followed by more of the same with no higher return (Moreira and Muir, 2017, the source of `crypto-vol-managed-hourly`). So scaling down when the coins are wild cuts risk more than return.
- **The rebound.** Miralles-Quiros and Miralles-Quiros (2022), the source of `crypto-hourly-shock-rebound`, find that bitcoin overreacts to negative hourly shocks and recovers part of the fall within 6 to 24 hours. Who loses: holders who sell into a crash hour and pay the dealer's discount for immediacy.
- **The pool, and netting.** After a crash, the volatility-managed sleeve sells, because its trailing volatility jumps, while the rebound sleeve buys. In a pool, those trades net against each other before costs. Alone, the rebound sleeve paid its full spread in the widest hours, and costs took 410% of its Sharpe ratio before costs. The pool is never levered: the requests are scaled so that they sum to 1 at most.

## The sources

- Moreira and Muir (2017), the source of `crypto-vol-managed-hourly`: sample end 2015, published 2017, as its spec gives them.
- Miralles-Quiros and Miralles-Quiros (2022), the source of `crypto-hourly-shock-rebound`: published 2022, as its spec gives it. It gives no sample end here.
- The pool itself has no `source`: no source tests this pool, so it has no sample end, publication date or "after the source" split.
- The two members' own write-ups. The members were chosen with their results known: the hourly volatility sleeve is the only hourly crypto strategy whose verdict is not "rejected", and the rebound sleeve was chosen because it is idle most of the time. That is selection on the same sample, so the result is in sample.
- The shared pool rule (#1427) and its verdict notes in `docs/soundness.md` (#1535).

## What the dependency graph says

The latest build (2026-12-08) has BTC-USD and ETH-USD as members. No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`, so no edge into the coins has been read out. The thesis uses no edge from the graph.

## The exact rule

- Strategies: `crypto-vol-managed-hourly` (BTC-USD and ETH-USD by inverse 168-hour volatility, scaled down to 40% a year, with a 25% buffer) and `crypto-hourly-shock-rebound` (each coin long, in equal shares, while any of its last 24 hours had a z-score below −4 over 720 hours, else bills). Both act each hour on Coinbase Exchange's hourly bars.
- Weighting: `shared_pool`, with no cap. Each member's weight is its request over its demand, and trades are netted across the members before costs.
- The Sharpe ratio is read over bills.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills above `crypto-vol-managed-hourly`'s over the same span, with costs that take less than a third of the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below `crypto-vol-managed-hourly`'s over the same span. Then the rebound sleeve added cost or risk, and no return. The main risk is the rebound sleeve's own loss: alone it lost nearly all its capital after costs, so even 12% of hours in it may cost more than netting saves.
