# Price Discovery and Trading in Modern Prediction Markets

## Citation

Hunter Ng, Lin Peng, Yubo Tao and Dexin Zhou. [FFMM presentation](https://hunterng.com/files/conferences/ff-slides_v20260905.pdf), Lancaster University, 10 September 2026.
The slides list Baruch College, CUNY for Ng, Peng and Zhou and the University of Macau for Tao.
The [2027 AEA programme](https://www.aeaweb.org/conference/2027/program/1722) lists Tao at Singapore Management University.
The slides give no code, data archive or funding statement.

## Status

**Planned.** #5250 tracks the manuscript checks. #3722 covers a comparison of football prices across venues.

## Read

On 2 January 2027 a web-fetch agent read the AEA abstract and all 17 slides directly.
SSRN blocked the [working paper](https://doi.org/10.2139/ssrn.5331995). The two sources cover different samples.

## Summary

**Claim.** The AEA abstract says Polymarket led Kalshi before the 2024 US election, especially during active, liquid periods.
It links net large-trade imbalance to subsequent returns and stronger directional flow to price leadership.
The slides find that the leader varies by category.

**Method.** The authors compare Polymarket, Kalshi, PredictIt and Robinhood from 4 October to 5 November 2024.
They fit a vector autoregression to 30-minute returns on Polymarket and Kalshi for each candidate.
The wider panel spans 13 September 2023 to 29 March 2026 and covers 1,972 market pairs in 1,533 events.
The authors classify events into 11 categories, find similar text and ask a language model to select the best event match.
They then pair the most liquid markets within each event.

Slide 13 counts a trade if its dollar value meets either test.

- It reaches both $1,000 and the previous hour's 99th percentile.
- It reaches both $500 and 10% of the previous hour's market volume.

**Findings.** Slides 9–13 report these lag coefficients. Each column gives the direction from the earlier return to the later return.

| Sample | Polymarket to Kalshi | Kalshi to Polymarket |
| --- | ---: | ---: |
| Trump win | 0.198 | −0.034 |
| Harris win | 0.106 | 0.048 |
| All pairs, equal weights | 0.100 | 0.095 |
| All pairs, volume weights | 0.265 | 0.636 |
| Politics, volume weights | 0.178 | −0.028 |
| Sports, volume weights | −0.074 | 1.414 |

The authors report significance in both directions for both pooled estimates.
When Polymarket has low large-trade activity relative to Kalshi, the Kalshi to Polymarket coefficient is 0.196.
High relative activity reduces it by 0.186. The reverse coefficient starts at 0.077 and falls by 0.026, a change that lacks statistical significance.

## Where the claims go beyond the evidence

**Activity has no direction.** Slide 13 compares activity across venues. It does not explain how the authors sign trades or form the abstract's net imbalance.
The 30-minute return interval leaves the signed forecast horizon, lag count and clock alignment open.
The slides give significance markers but no confidence intervals or adjustment for multiple tests.

**Similar titles can hide different payouts.** The authors use resolution terms and sources to score insider and manipulation risk.
They do not document a pairwise check of deadlines, settlement sources or void rules.

**Two prints do not guarantee two fills.** Slide 8 pairs opposing election trades within five minutes.
It estimates $2,581,976 gross and $1,008,230 after a flat 2% cost. The authors flag access restrictions.
Neither simultaneous price differences nor lag coefficients show what size remained after a trader saw the first print.

## Use in this repo

**Different signals.** [Mitts and Ofir](informed-trading-prediction-markets.md) screen wallet–market pairs for informed trading.
[Saguillo and colleagues](prediction-market-arbitrage.md) study inconsistent payouts within Polymarket. Neither establishes which venue moves first.
The hourly [Bitcoin rule](../../registry/strategies/polymarket-btc-daily-whale-vs-crowd.md) follows at least 70% of three-hour net taker dollars against a majority of wallets.
It holds to resolution on one venue. Its Sharpe ratio was 0.27 and the project rejected it.
The paper gives no reason to reverse that verdict.

**A partial replication.** In `registry/tickers/`, `POLYMARKET-US-ELECTIONS` has prices without size or side.
`KALSHI-FED` and `POLYMARKET-FED` offer a candidate sample after 29 March 2026.
The `kalshi` and `polymarket-wallets` datasets record trade times, sizes and sides. Polymarket limits trades to three years.
Check the original rules for each meeting and rate bound first. Rule hashes alone cannot prove equivalence.
Map buys of Yes and sales of No to positive flow. Reverse the sign for the other trades.
Freeze that convention and the size thresholds before testing later meetings.
Compare next-half-hour returns against a model with only the venue's own lags. Cluster errors by meeting and repeat with shifted clocks.
This tests a proposed horizon in one category. The registry alone gives no count of complete pairs.

**Execution needs more data.** Neither trade feed supplies synchronized historical books or receipt times.
The football snapshots in `kalshi-matches` cover one venue at selected times.
For #3722, record both books and local receipt times. Wait for order latency, cross the spread, consume available depth and charge each venue's fees.
Count unmatched legs and their unwind costs before reporting a profit.
