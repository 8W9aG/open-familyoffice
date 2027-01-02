# Base metals after South African stocks rise, daily

## The claim

Each day at the US close, holding DBB (the Invesco DB Base Metals Fund, tracking aluminium, zinc and copper futures) when EZA (the iShares MSCI South Africa ETF) rose over the last trading day, and holding three-month US Treasury bills otherwise, earns a higher risk-adjusted return (Sharpe ratio) than DBB bought and held, with a smaller maximum drawdown, and the edge persists after 2020-01-01.

## The mechanism

South Africa's equity market is concentrated in diversified global mining houses, industrial-metal and bulk-commodity producers, and firms with large emerging-market and Chinese demand exposure. Because EZA trades in New York alongside US macro and risk-appetite flows while DBB tracks London Metal Exchange (LME) base-metal futures whose primary official settlement takes place earlier in London (before the US equity close), news about global industrial demand, emerging-market risk appetite and mining equities that arrives during the US afternoon can show up in EZA's 16:00 New York close before it is fully reflected in DBB's underlying LME futures and thinner ETF order book. When EZA closes higher on day $t$, industrial-demand and mining sentiment has improved, predicting a positive follow-through in DBB on day $t+1$; when EZA closes flat or lower, stepping into Treasury bills avoids negative follow-through days.

The counterparty who loses to the rule is the passive or slow-rebalancing holder of base-metal funds and LME futures who stays fully exposed across negative-sentiment days and adjusts only at the next London session rather than reacting to the US close in mining-linked equities.

A major practical counter-force is trading cost: a one-day return changes sign roughly every second trading day, creating very high turnover (on the order of 120 to 130 round trips a year). Moreover, DBB has no registered quoted spread in the registry, so the harness charges a range-based spread estimate that is largely daily volatility. Even if a real gross lead-lag existed before 2020, it may fail to clear daily trading costs or may have decayed out of sample after 2020.

## The sources

- **The dependency graph's build as of 2020-01-01 (`all-2020-01-01`),** the main source. Both its sample end and its publication date are `2020-01-01`. It found the daily Granger edge `yahoo-finance/EZA -> yahoo-finance/DBB` at lag 1 with a positive sign ($q = 8.2 \times 10^{-4}$; `registry/graphs/suggested-edges.json`). The draw `draw-1214231619` (`explore`, `commodities`, `daily`) suggested both `DBB` and this edge. Because the build saw every day up to `2020-01-01`, the span after `2020-01-01` is out of sample, and under protocol version 8+ (#2744) the verdict reads only the periods after `2020-01-01`. An edge is a hypothesis, not a result (`docs/soundness.md` O10; `papers/graph-edges-out-of-time/`).
- No ticker report in `docs/tickers/` covers `DBB` or `EZA`.
- `dbb-danish-rate-easing` (paper trade) is a monthly strategy on `DBB` driven by Denmark's three-month interbank rate (`IR3TIB01DKM156N`), and `slv-follows-eem-hourly` (rejected) tested a one-day emerging-market equity edge (`EEM -> SLV`) on hourly bars with long-short sizing. This unit tests a different daily cross-market edge (`EZA -> DBB`), on a different asset and horizon, with long-or-cash sizing, so it is a new family (first trial), not a revision.
- No paper is the source; this is an unattended run, so no external literature was searched.

## What the dependency graph says

No ticker report exists in `docs/tickers/` for `DBB` or `EZA`. In the 2020-01-01 snapshot (`registry/graphs/suggested-edges.json`, graph `all-2020-01-01`), two usable edges target `yahoo-finance/DBB`:

- `yahoo-finance/EZA -> yahoo-finance/DBB`: lag 1, sign +1, Granger, daily, $q = 8.2 \times 10^{-4}$.
- `fred/IR3TIB01DKM156N -> yahoo-finance/DBB`: lag 3, sign −1, Granger, monthly, $q = 2.1 \times 10^{-10}$ (already tested in `dbb-danish-rate-easing`).

This thesis rests directly on the daily `EZA -> DBB` edge and agrees with its positive sign and one-day lag. It does not use the monthly Danish rate edge.

## The exact rule

- **Traded ticker:** `DBB` (Yahoo Finance daily bars, NYSE Arca).
- **Read-only signal ticker:** `EZA` (`reads: [EZA]`, Yahoo Finance daily bars, NYSE Arca; never held, costed or included in the benchmark).
- **Horizon:** `daily`, filled at the close.
- **Signal and gate:** `return(ticker(EZA), day) > $zero`, with `day: 1` and `zero: 0`. When EZA's one-day close-to-close return is strictly positive, hold `DBB` with 100% of the book (`weights: equal`, `side: long`, `score: price(dividends: reinvested)`). Otherwise hold three-month US Treasury bills (`DTB3`).
- **Benchmark:** `DBB` bought and held (the default for a single long-only ticker).
- **Parameters:** `day: 1` (the exact lag of the Granger edge) and `zero: 0` (the sign boundary). Neither parameter is tuned.
- **Source and edges fields:** `edges` names `{graph: all-2020-01-01, source: yahoo-finance/EZA, target: yahoo-finance/DBB, method: granger}`, and `source` names `all-2020-01-01` with `published: 2020-01-01`.

## The result expected, and what refutes it

**Expected:** Before trading costs and before `2020-01-01`, DBB should earn a higher mean daily return on days after EZA closed up than on days after EZA closed down, consistent with the Granger edge. Net of costs, however, daily switching on an ETF without a quoted spread (charged a range-based volatility spread estimate on ~125 round trips a year) is likely to create heavy cost drag, and the cross-market lag may also have shrunk after `2020-01-01`. The rule only earns a positive verdict if the post-2020 edge is large enough to beat both costs and DBB bought and held.

**Refuted if:**
1. The net Sharpe ratio after `2020-01-01` (or over the full sample) fails to beat DBB bought and held.
2. The post-`2020-01-01` mean excess return over DBB is not positive.
3. Even before costs, the post-`2020-01-01` mean daily return of DBB following positive EZA days is not meaningfully above its return following non-positive EZA days (showing the edge decayed out of sample rather than merely dying on spread estimates).
