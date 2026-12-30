# Four asset classes at past risk, with the crypto share split over three weekly signals

Draw `draw-1230032336`: a revise draw for a weekly portfolio in the crypto market. It drew `equities-weekly-four-assets-past-risk-pool`, the parent below. This unit is a new trial in that unit's family, which starts at `inverse-volatility`. A portfolio spec has no `family` field, so the description names the family. The old units and their results stay published. This thesis was written before any test of this unit.

## What failed in the parent

The parent is a candidate. Its Sharpe ratio is +0.84 and its maximum drawdown is 7.7%. Its write-up reports two weak points that this unit addresses:

- **It only tied with an equal mix of its sleeves.** From 2017-02-01, the Sharpe ratio over bills was +1.12 for both.
- **Each asset class rests on one rule.** Crypto gives 26% of the variance from 2017, and one signal, the coins' own 180-day trend, decides all of it. A false exit of that signal takes the whole crypto share to bills.

## The claim

If the crypto share of the risk is split equally over three weekly signals from different sources, the pool has a higher Sharpe ratio over bills than the parent, which gives that share to one signal.

## The mechanism

- **The signals are nearly unrelated.** `crypto-weekly-two-of-three-pool` measured correlations of −0.10, −0.03 and +0.28 between the coins' trend, US financial conditions and the Federal Reserve's Treasury holdings. So their errors should come at different times.
- **The exposure rises with each vote.** That portfolio held as much on two votes as on three, and its claim was refuted. The coins rose about four times as fast on three votes as on two. Here each signal has its own size, so each vote adds to the position. That write-up proposed this change.
- **The other sleeves stay as they are.** So a difference from the parent comes only from the crypto share.

Who loses: leveraged holders of coins who must sell when funding tightens, and holders who sell in a fall and buy back after prices have recovered. For the other sleeves, the parent's thesis says who loses.

**The weak point.** All three rules hold the same two coins. Their daily returns have correlations of +0.64 to +0.83. So the split can improve the timing of the crypto share, but not diversify what it holds. Crypto is about a quarter of the risk, so the gain for the pool can only be small.

## The sources

- Carver (2015), reviewed in `docs/literature/systematic-trading-carver.md`: combine rules with fixed, simple weights, because fitted weights mostly fit noise. The split here is equal.
- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`, for equal risk over the asset classes.
- Liu and Tsyvinski (2021), the trend rule's source. Issue #1158 is open for its review.
- Che, Copestake, Furceri and Terracciano (2023), the Fed rule's source. Issue #2256 is open for its review.

No source tests this mix. A portfolio spec has no `source` field, so the harness gives no split at a source's date.

**The choice carries hindsight.** I read the records of the parent, of the three crypto rules and of `crypto-weekly-two-of-three-pool` first. I knew that the three rules at equal weights had a Sharpe ratio over bills of +1.06, against +1.01 for the trend rule alone. So a small gain is likely, and it is weak evidence. The spec sets `chosen_by_results`, so the portfolio can't earn "paper trade" until later returns pass on their own. Its `search` states six trials: the parent's five and this unit.

## What the dependency graph says

Of the five tickers, only `GLD` has a research report (`docs/tickers/GLD.md`). Its section 4 names no usable edge into `GLD`. The portfolio rests on no edge of the graph.

## The exact rule

- **Unchanged sleeves:** `hyg-lending-standards` (HYG), `volatility-managed-spy` (SPY) and `gold-real-yield` (GLD), each at a target volatility of 2.5% a year.
- **The crypto share:** `crypto-momentum-180d`, `crypto-nfci-turn` and `crypto-fed-holdings-growth`, each at a third of 2.5%, which is 0.833% a year. They hold BTC-USD and ETH-USD, or bills.
- **All else is the parent's:** `shared_pool` with a budget of 100% of the capital, a size from each sleeve's own volatility so far, a warm-up of 365 days, a band of 5%, and bills as the benchmark.

The three crypto rules don't move exactly together, so the crypto share has a volatility a little below 2.5%. I don't scale it up, because the scale would come from correlations that I already know. I run no other split.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills within 0.05 of the parent's for the full run, and 0.00 to +0.08 above it from the day when all six sleeves have a size. I expect a maximum drawdown between 6% and 9%.

I compare the two on the days that both records share, from the first day on which all six sleeves have a size. I also give the 95% interval of the gap, from a bootstrap of the paired daily returns in blocks of 63 days.

Refuted if one of these is true:

- From that day, the Sharpe ratio over bills is at or below the parent's.
- From that day, the three crypto sleeves together, at the pool's sizes, have a Sharpe ratio over bills at or below that of `crypto-momentum-180d` at its size in the parent.
- The maximum drawdown is more than 10%.
- The deflated Sharpe ratio is below the harness's level.

If neither of the first two is true but the interval of the gap includes zero, the claim is not refuted and not shown.
