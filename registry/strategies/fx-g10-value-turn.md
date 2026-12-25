# G10 five-year currency value, held only when momentum agrees

Draw `draw-1225023929`: a revise draw for `eurusd-real-value-turn` (`strategies`, `fx`, `quarterly`), in the family `fx-five-year-value`. This thesis is committed before any test.

## The claim

A currency that is far from its five-year value reverts, and it pays to wait until the reversion has started. So hold a G10 dollar pair on its value side only when its 12-1 month momentum points the same way. Hold three-month bills in place of each other pair. Across seven pairs, this rule beats bills after costs and carry.

## What failed in `eurusd-real-value-turn`

`eurusd-real-value-turn` held the euro only when a 10% real misalignment and 12-1 month momentum agreed. It was rejected, with a Sharpe ratio of +0.00 and +1.4% a year against bills' +1.5%. Its write-up gives the cause:

- **Too few signals.** One pair gave seven held spans, about ten quarters in eighteen years. The rule held nothing after October 2018. So the test could not tell the result from no edge.
- **The filter itself did what it had to do.** The drawdown fell from 18.8% to 8.6%, and most of the value-trap quarters went to bills.

The write-up names the remedy: the same rule on the G10 pairs. This revision tests that. It changes the universe, and it changes the value score from real to nominal, because the grammar can't read a different CPI for each pair (#1188). It changes nothing else in the signal.

It is also a direct test of the filter on `fx-g10-value-band`, which holds the same seven pairs at the same band with no filter. That unit was rejected with a Sharpe ratio of −0.09.

## The mechanism

Asness, Moskowitz and Pedersen (2013) find that value and momentum returns correlate negatively in each asset class that they study, currencies included. Value says where a price should go. Momentum says if the price has started to go there. A currency that is cheap and still falls can become much cheaper, and its holder often pays carry in that time. A currency that is cheap and rises has passed the turn.

Taylor, Peel and Sarno (2001) give the reason for the band: real exchange rates revert to purchasing power parity faster when the misalignment is large.

The losers are the holders who sell a cheap currency late, after its long fall, and hedgers who must keep their positions through the turn.

**The reason for doubt.** `fx-g10-value-momentum` already combined the two signals on these seven pairs, by rank, and lost 1.1% a year. That rule is always fully invested. It holds a pair with a middle rank on each signal, and it can hold a pair whose two signals disagree. This rule holds neither. If the agreement of the signals has no value either, this rule fails too.

## The sources

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Its data end in July 2011 (sample end 2011-07-31), and the issue is June 2013 (published 2013-06-01). It is the main source of both signals. It does not test an agreement filter.
- Taylor, M. P., Peel, D. A., & Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates. *International Economic Review*, 42(4), 1015–1042 (#1241).
- `eurusd-real-value-turn`, `fx-g10-value-band` and `fx-g10-value-momentum` in this registry.

**The dependency graph.** The thesis uses no edge. The report on `EURUSD` (`docs/tickers/EURUSD.md`, section 4) says that the latest build has no usable edge into that pair.

## The exact rule

- **Tickers:** `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`.
- **Horizon:** `quarterly`. **Benchmark:** `cash`. **Family:** `fx-five-year-value`.
- **Value score `v`:** `0 − return(price, 1260)`. It is positive when the base currency fell over five years.
- **Momentum `m`:** `lag(return(price, 231), 21)`, the return over 231 bars that ends 21 bars ago.
- **Condition:** (`v > 0.10` and `m > 0`) or (`v < −0.10` and `m < 0`).
- **Sizing:** inverse volatility over 252 bars, `side: sign` on `v`, and at most 25% in each pair. The rest earns bills. A held pair earns or pays its carry.

All the parameters come from `eurusd-real-value-turn` or `fx-g10-value-band`. None is new, and none was tuned.

## The result expected, and what refutes it

Expected: a mean gross exposure between that of `eurusd-real-value-turn` (14%) and that of `fx-g10-value-band` (59%), a return above bills', and a smaller drawdown than `fx-g10-value-band`'s 22%.

The thesis is refuted if one of these is true:

- The net Sharpe ratio over bills is zero or below.
- The net Sharpe ratio is not above that of `fx-g10-value-band`, so that the filter adds nothing across the pairs.

A candidate must also pass the harness's checks, such as a DSR of 0.95 over the family's trials.
