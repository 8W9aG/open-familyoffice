# Hourly volatility-managed crypto and a crash-rebound sleeve, in one shared pool

Draw `draw-1210222909`: an explore draw for an hourly portfolio in the crypto market. Its suggestions named `crypto-real-yield-or-trend` and the `shared_pool` weighting. No portfolio in the registry used `shared_pool` before this one. This thesis was written before any test.

## In brief

- **Claim:** In a shared pool, a crash-rebound sleeve takes the capital that an hourly volatility target leaves idle, and lifts the Sharpe ratio above the volatility sleeve's.
- **Rule:** Each hour, `crypto-vol-managed-hourly` and `crypto-hourly-shock-rebound` each get the gross exposure they ask for, scaled down pro rata when the requests sum to more than 1.
- **Result:** Sharpe +0.21 against buy and hold's +0.98 from 2015 to 2026, with a drawdown of 97% against 91%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --only crypto-hourly-vol-rebound-pool`, one run of `portfolios.evaluate_portfolio`, on Coinbase Exchange's hourly bars from 2015-01-01 to 2026-12-10 (104,674 hours). Idle cash earns FRED's three-month bill rate (`DTB3`), +2.2% a year over the span, and the result is before UK tax. The members' columns are each member alone over the same span, from the record's `members` series, with the Sharpe ratio over bills.

**Verdict label of the first run: rejected.** The deflated Sharpe ratio is 0.604 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over buy and hold after costs and tax is −0.000113 an hour. The pool-candidate check fails too: the exposure-matched null gives p = 0.912.

| Metric | Pool, net | `crypto-vol-managed-hourly` | `crypto-hourly-shock-rebound` | BTC-USD and ETH-USD held |
| --- | --- | --- | --- | --- |
| A year | −8.7% | +30.0% | −50.9% | +56.8% |
| Volatility | 55.6% | 42.7% | 43.4% | 82.8% |
| Sharpe ratio | +0.08 | +0.78 | −1.47 | +0.93 |
| Max drawdown | −98.3% | −73.4% | −100.0% | −90.7% |

The pool used 75.6% of the book on average: 68.2% for the volatility sleeve and 7.2% for the rebound sleeve. Its turnover was 0.59% of the book an hour, and costs took 89% of its Sharpe ratio before costs, over Carver's limit of a third. The correlation of the pool's hourly returns with the volatility sleeve's is 0.89.

**The thesis did not hold.** The net Sharpe ratio, +0.08, is far below the volatility sleeve's +0.78 over the same span. The pool trailed that sleeve in 11 of the 12 years; it was ahead only in 2017 (+807% against +767%). The rebound sleeve took only 7% of the capital on average, but it took it in the hours after a crash, which are the most volatile hours and the widest spreads. There it took capital that the volatility sleeve would have kept in bills, so the pool's volatility rose from 42.7% to 55.6%. The netting of the two sleeves' trades did not save enough to pay for the rebound sleeve's own loss. Its contribution was −0.0000164 an hour, against the volatility sleeve's +0.0000415. In 2018 and 2022 the pool lost 85% and 73%, against 64% and 52% for the volatility sleeve alone.

The shared pool rule did what it should: it never levered the book, and it left the capital that no member asked for in bills. The fault is the member that it pooled. A shared pool can't make a losing sleeve earn; it only gives it capital when it asks.

## The rerun after #3473

In the first run, the volatility sleeve's 25% buffer compared its target with the pool's net weights, not with its own book (#3473), so it almost never kept a holding. Now it buffers against its own book, as the tick does. The rerun on 2026-12-19, as of the record's time, gives a net Sharpe ratio of +0.21 (it was +0.08 when this page was written), −2.1% a year, and a drawdown of 96.8%. The turnover is 0.52% of the book an hour, and the costs still take 77% of the Sharpe ratio before costs. The local data differ from the first run's only in the last 122 hours. The verdict is still **rejected**: the deflated Sharpe ratio is 0.766 against 0.95.

## What the pool had to do without

- **The member that the draw suggested.** `crypto-real-yield-or-trend` is monthly, and one run can't hold it next to an hourly member on the same coins (#2614). That pairing, which the first thesis proposed, is not tested here.
- **Quoted spreads.** The coins' spreads are estimated from each hour's range (#1175). That estimate is widest in the hours after a crash, which are exactly the hours in which the rebound sleeve buys. Quoted spreads would show whether the cost is as high as the harness charges.
- **No family field.** A portfolio spec has no `family` yet (#1554), so the deflated Sharpe ratio counts 1 trial, though the first thesis's pairing was planned and replaced before any test.

## Literature

Both members' sources are covered: Moreira and Muir (2017) in `docs/literature/volatility-managed-portfolios.md`, and Miralles-Quirós and Miralles-Quirós (2022) by the open issue #1790. No new literature issue was opened.
