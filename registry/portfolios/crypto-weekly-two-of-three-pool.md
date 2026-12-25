# Bitcoin and ether, held in full while two of three weekly signals agree

Draw `draw-1225170303`: an explore draw for a weekly portfolio in the crypto market. This thesis was written before any test of the portfolio.

The draw suggested `amd-nvda-leader-diffusion`, `football-draw-fade-england`, `football-low-scoring-draws`, `football-tv-slot-underdogs`, `sndk-memory-wfe-pairs` and `time-series-momentum-long-capped-risk-jump`, with `inverse_volatility` weighting. None of the six is a weekly crypto rule, so this portfolio holds none of them. It doesn't take the suggested weighting either. Inverse volatility gives the most capital to the member that was out of the market most often in its window, because bills have no volatility. That is a statement about the past year, not about how many signals say to hold coins now. The rule below reads the signals now.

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
