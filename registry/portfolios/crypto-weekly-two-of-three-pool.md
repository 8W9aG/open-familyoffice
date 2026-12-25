# Bitcoin and ether, held in full while two of three weekly signals agree

Draw `draw-1225170303`: an explore draw for a weekly portfolio in the crypto market. This thesis was written before any test of the portfolio.

The draw suggested `amd-nvda-leader-diffusion`, `football-draw-fade-england`, `football-low-scoring-draws`, `football-tv-slot-underdogs`, `sndk-memory-wfe-pairs` and `time-series-momentum-long-capped-risk-jump`, with `inverse_volatility` weighting. None of the six is a weekly crypto rule, so this portfolio holds none of them. It doesn't take the suggested weighting either. Inverse volatility gives the most capital to the member that was out of the market most often in its window, because bills have no volatility. That is a statement about the past year, not about how many signals say to hold coins now. The rule below reads the signals now.

## In brief

- **Claim:** An exit from bitcoin and ether that two of three weekly signals confirm is less often an error, so a pool that waits for the second signal beats each signal alone.
- **Rule:** Each week, hold the coins in full while two of trend, financial conditions and Fed holdings say so, half while one does, else bills.
- **Result:** Sharpe +1.03 against buy and hold's +1.06 from 2015 to 2026, with a drawdown of 81% against 88%; candidate.

## The claim

Three weekly rules hold BTC-USD and ETH-USD or bills, and each reads a different source: the coins' own trend, US financial conditions, and the Federal Reserve's Treasury holdings. A pool that is fully invested while at least two of them are in, half invested while one is, and in bills while none is, has a higher net Sharpe ratio than each member alone and than the two coins bought and held.

## The mechanism

- **A false exit is dear in crypto.** The coins' return over the sample is large, and each member's own test failed on its excess over holding the coins. Each is out of the market for a quarter to a half of the time. Much of that time the coins rose.
- **The three sources should err at different times.** The trend rule leaves after a fall has started and returns late. The financial conditions rule leaves when conditions are tight and still tightening, whatever the coins do. The Fed rule leaves when its Treasury holdings stop growing, which changes over months. An exit that only one of them calls is more often an error than one that two call.
- **The pool needs a second signal before it cuts.** At a cap of one half, two members fill the capital. A third adds nothing, and the loss of one of three takes nothing away. Equal weights would sell a third of the coins at each single exit. So the pool pays for fewer trades, and holds more, than equal weights do.

Who loses: leveraged holders who must sell when funding tightens, and holders who buy back only after prices have recovered.

**The weak point.** All three rules hold the same two coins, and the coins move together. The pool can only improve when to hold them. It can't diversify what it holds. It also holds more than its members do on average, so its drawdown may be no smaller than theirs.

## The sources

- Liu and Tsyvinski (2021), the trend member's source. Issue #1158 is open for its review.
- Che, Copestake, Furceri and Terracciano (2023), the Fed member's source. Issue #2256 is open for its review.
- Carver (2015), reviewed in `docs/literature/systematic-trading-carver.md`: combine rules with fixed, simple weights, because fitted weights mostly fit noise. The pool fits no weight.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample.

No source tests this combination, so there is no sample end, publication date or `after the source` split.

## What the dependency graph says

`docs/tickers/` has no report for BTC-USD or ETH-USD, and no member names a graph edge. The thesis uses no edge.

## The exact rule

| Member | Reads | Holds the coins while |
| --- | --- | --- |
| `crypto-momentum-180d` | each coin's price | that coin's 180-day return is above zero |
| `crypto-nfci-turn` | FRED `NFCI` | the 4-week mean is at or below its 52-week mean, or at or below its value 4 weeks earlier |
| `crypto-fed-holdings-growth` | FRED `TREAST` | the holdings are above their level 13 weeks earlier |

- **Weighting:** `shared_pool` with `cap: 0.5`. Each member that is in asks for half of the capital, and one that is out asks for nothing. Three requests are scaled down to a third each. Capital that no member asks for stays in bills. The cap is the one at which two of three signals fill the capital. No other cap is run.
- **Horizon:** weekly, as for every member, with each member's registered parameters.
- **Costs and defaults:** the harness's defaults, with orders netted across the members before costs.
- **Benchmark:** the harness's own, the members' tickers bought and held.

**How the members were chosen, and the hindsight in it.** They are one weekly rule for each source that isn't another version of a source already held. `bitcoin-ether-appetite-weekly` reads the coins' prices, as the trend rule does. The Baa spread rules read credit conditions, which the NFCI covers. `crypto-attention-weekly` reads page views, and is left out because its own result was poor (Sharpe ratio +0.18). `crypto-momentum-180d` and `crypto-nfci-turn` are revisions that followed weaker first rules. So the choice rests on results, and the spec says so with `chosen_by_results: 2026-12-26`. The portfolio can't be a paper trade until its returns after that date pass on their own.

## The result expected, and what refutes it

I expect:

1. A net Sharpe ratio between +1.0 and +1.3, near the best member's.
2. A mean exposure above 70%, and a maximum drawdown between 65% and 85%.
3. The verdict `candidate` or `rejected`.

The claim is refuted if the pool's net Sharpe ratio is at or below that of its best member over the same span, or at or below that of the coins bought and held. The rule won't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only crypto-weekly-two-of-three-pool`, once, on a store filled for this portfolio alone. The ledger counts 1 trial. The run has 4,175 daily periods from 2015-07-21 to 2026-12-24. The benchmark is BTC-USD and ETH-USD in equal shares, reset each week. The record is `backtests/portfolios/crypto-weekly-two-of-three-pool.json`. Its returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's excess and Sharpe gap over the benchmark are after UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. These checks fail:

- StepM doesn't reject zero alpha.
- After costs and tax, the monthly Sharpe ratio over bills is 0.015 below the benchmark's, with a one-sided p of 0.75.
- The maximum drawdown is 81%, over the cap of 50%.
- No period ends after the members were chosen, so the portfolio can't be a paper trade yet.
- It doesn't qualify for the shared pool. Random timing at the same exposure does as well or better in 79% of draws.

**The claim is refuted, on both of its tests.** The table's Sharpe ratios are the mean daily return over bills, divided by its standard deviation and annualised. They come from the record's series, and differ a little in method from the record's own +1.03 and +1.06.

| 2015 to 2026 | A year | Volatility | Sharpe over bills | To 2019 | From 2020 | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The pool** | **+55.4%** | **64%** | **+0.98** | **+1.40** | **+0.68** | **−81%** |
| The coins, bought and held | +62.2% | 73% | +1.00 | +1.30 | +0.78 | −88% |
| `crypto-momentum-180d` alone | +57.0% | 61% | +1.01 | +1.49 | +0.66 | −87% |
| `crypto-nfci-turn` alone | +57.7% | 64% | +1.00 | +1.19 | +0.86 | −90% |
| `crypto-fed-holdings-growth` alone | +34.1% | 54% | +0.78 | +1.20 | +0.52 | −86% |

The pool is 0.03 below its best member and 0.02 below the coins. A block bootstrap of 30-day blocks, made after the test, gives those gaps standard errors of 0.14 and 0.11. So the data can't tell the pool from the coins or from its two better members. Nothing here shows that it is worse, and nothing shows the gain that the claim needs.

The three expectations were right: a Sharpe ratio between +1.0 and +1.3, a mean exposure above 70% (it was 83%) with a drawdown between 65% and 85%, and a verdict of `candidate`.

**Why it failed: the third vote carried the most information, and the cap ignores it.** This count was made after the test, from the record's series:

| Members in | Share of days | The pool holds | The coins' mean return over bills, a day | Standard error |
| --- | ---: | ---: | ---: | ---: |
| 3 | 28% | 100% | +0.49% | 0.13% |
| 2 | 44% | 100% | +0.12% | 0.08% |
| 1 | 24% | 50% | −0.01% | 0.11% |
| 0 | 4% | 0% | +0.31% | 0.32% |

- The first half of the mechanism fits these counts. On days when only one member was out, the coins still rose, so a lone exit cost return.
- The second half doesn't. The pool treats two votes like three, though the coins rose about four times as fast on three. The three members at 1/N hold less on two votes. They have a Sharpe ratio over bills of +1.06 and a drawdown of 73%, both better than the pool's. That is the harness's own baseline run, and its gap of 0.08 over the pool is also small against the noise.
- The Fed rule is the member that was most often out alone, on 1,328 days. The coins rose by 0.18% a day over bills on them. So the pool mostly overruled its weakest member, and what was left was close to the other two.

**Three sources, one position.** The signals themselves are nearly unrelated: their correlations are −0.10, −0.03 and +0.28. The members' daily returns still have correlations of +0.64 to +0.83, because all three hold the same two coins when they are in. The pool lost 54% in 2022, against 66% for the coins and 20% for the trend rule alone. Its largest fall ran from 2018-01-13 to 2020-03-12.

**The equal-weight sibling.** `crypto-macro-signal-mix` also holds `crypto-momentum-180d`, with three slower macro rules at a quarter each. Its record has a Sharpe ratio of +1.31 to 2026-12-15. Its members differ, so this isn't a clean comparison of the two weightings.

**Costs.** They take 11% of the Sharpe ratio before costs, within Carver's limit of a third.

A next revision could make the exposure rise with each vote, or drop the Fed rule. Both ideas come from this result, so each would be a new trial with hindsight.

## What it had to do without

- **Other falls.** The coins have about eleven years of prices from Coinbase and three large falls, so few exits test the claim.
- **Coins that failed.** Both coins are survivors.
- **The NFCI's leverage subindex.** `crypto-nfci-turn` lists it under `wanted`. The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover Carver (2015) and DeMiguel, Garlappi and Uppal (2009). Issues #1158 and #2256 are open for the other two sources. So I opened no literature issue.
