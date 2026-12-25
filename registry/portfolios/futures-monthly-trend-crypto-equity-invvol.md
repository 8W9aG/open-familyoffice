# Futures trend, crypto and equity timing, monthly, under inverse volatility

Draw `draw-1218041615`: a revise draw for a monthly portfolio in the futures market. It drew `fx-daily-cross-asset-invvol`. This unit is a new trial in that family. A portfolio spec has no `family` field, so the description names the family, as `cross-asset-daily-invvol-earning-sleeves` does. The old unit and its result stay published. This thesis was written before any test of this unit.

## In brief

- **Claim:** With futures trend in place of a losing commodity sleeve and a monthly cadence, the parent's inverse-volatility mix beats its best sleeve.
- **Rule:** Hold `time-series-momentum-futures-long`, `crypto-vix-calm` and `equity-premium-timing`, reweighted each month by inverse volatility over 252 daily closes.
- **Result:** Sharpe +0.66 against buy and hold's +0.57 from 1993 to 2026, with a drawdown of 17% against 84%; candidate.

## The claim

`fx-daily-cross-asset-invvol` failed in two ways. First, inverse volatility gave 41% of its weight to `commodity-hedging-pressure`, a long-short futures sleeve with low volatility and a negative Sharpe ratio. Second, the portfolio was daily, and its daily reweighting cost 62% of its Sharpe ratio before costs. Its diversification held: the sleeves' pairwise daily correlations were below 0.09.

This revision keeps the futures market and the inverse-volatility weighting, and changes two things. It replaces the commodity sleeve with a futures sleeve that has a known premium, trend following in futures, and it makes the portfolio monthly. So the claim is: a monthly inverse-volatility mix of `time-series-momentum-futures-long`, `crypto-vix-calm` and `equity-premium-timing` has a net Sharpe ratio above its best sleeve's.

## The mechanism

- With near-zero correlations, inverse volatility gives each sleeve about an equal share of risk. Then the mix's Sharpe ratio is about the sum of the sleeves' Sharpe ratios divided by the square root of their number. A sleeve with a negative Sharpe ratio pulls the mix down. That is what the commodity sleeve did in the parent.
- Trend following in futures earns from slow reaction to news and from hedgers who pay to lay off risk (Moskowitz, Ooi and Pedersen 2012). It tends to earn in long sell-offs, when the equity and crypto sleeves are in bills or losing. So its correlation with the two other sleeves should stay low.
- The two other sleeves are paid as the parent's write-up says: the equity sleeve by the equity premium when the term spread forecasts it, and the crypto sleeve by crypto's buyers in calm markets.
- A portfolio acts at its finest sleeve's horizon. All three sleeves are monthly or quarterly, so the portfolio reweights once a month, not each day. That should cut the cost of the reweighting, which was the parent's largest loss.

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum", the source of `time-series-momentum-futures-long`. Its spec gives the sample end as 2009 and the publication as 2012.
- The other sleeves' own sources, as their write-ups give them.
- The parent unit's result in `registry/portfolios/fx-daily-cross-asset-invvol.md`. This revision is chosen after that result was known, and after the futures sleeve's own record was published (a Sharpe ratio of +0.50 over bills, rejected alone). So the choice carries hindsight. This trial counts in the family with the parent and with `cross-asset-daily-invvol-earning-sleeves`.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## What the dependency graph says

The reports in `docs/tickers/` on NQ, ZB and ZC say that the latest build has no usable edge for them. No report covers ES, ZN, 6E, GC, HG, SPY, BTC-USD or ETH-USD. The portfolio rests on no edge of the dependency graph.

## The exact rule

- Sleeves:
  - `time-series-momentum-futures-long`: monthly. Long each of ES, NQ, ZN, ZB, 6E, GC, HG and ZC whose return over 252 weekdays is above 0, weighted by inverse 63-weekday volatility and capped at 25% each, bills otherwise. It replaces `commodity-hedging-pressure`.
  - `crypto-vix-calm`: monthly, unchanged. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise.
  - `equity-premium-timing`: quarterly, unchanged. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise.
- Removed: `commodity-hedging-pressure`, which lost, and `yen-stress-trend-exit`, which is daily and would keep the portfolio daily. Its Sharpe ratio over bills was +0.13 from 1993 in the parent's record.
- Weighting: `inverse_volatility` over a trailing window of 252 daily closes, as in the parent. Orders are netted across sleeves before costs. No buffer.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with costs that take less than a third of the Sharpe ratio before costs.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's,
- or the deflated Sharpe ratio is below the harness's level,
- or costs take more than a third of the Sharpe ratio before costs.

## The result

The harness says **candidate**. The run covers 1993-02-01 to 2026-12-16, 9,857 daily periods. The portfolio reweights when its monthly sleeves act. Before a sleeve's data start, it holds bills: the futures sleeve trades from September 2001, the equity sleeve from July 2003 and the crypto sleeve from August 2015. Each order pays its venue's costs, and the futures' rolls are in the returns, unadjusted (#464).

| Metric | Portfolio, net | Buy and hold |
| --- | --- | --- |
| A year | +7.4% | +15.8% |
| Volatility | 7.6% | 36.3% |
| Sharpe ratio | +0.65 | +0.54 |
| Max drawdown | −17.4% | −84.0% |

- The deflated Sharpe ratio is 1.000, above the level of 0.95, and StepM rejects zero alpha. The harness counted 1 trial: a portfolio has no `family` field, so its DSR doesn't count the parent or `cross-asset-daily-invvol-earning-sleeves`. With 3 trials, a DSR this close to 1 stays above the level. The mean excess over buy and hold is −0.048% a day, so that check fails. Buy and hold earns more, at almost five times the volatility.
- **The monthly cadence fixed the cost.** Costs take 12% of the Sharpe ratio before costs, within Carver's limit of a third. The parent's costs took 62%, and the daily sibling's 17%. Turnover is 0.64% a day, against 3.9% in the parent.
- **The drawdown is the gain.** The drawdown of 17% is less than half of the parent's 44% and of the sibling's 35%, at the sibling's Sharpe ratio of +0.65.
- **But the claim is refuted: the mix does not beat its best sleeve.** The Sharpe ratios over bills come from the record's member series, with the harness's own `labels.summary`. The two mixes assume fixed weights, no reweighting and no costs:

  | From | Portfolio, net | Mix, final weights | Equal mix | `crypto-vix-calm` | `equity-premium-timing` | `time-series-momentum-futures-long` |
  | --- | --- | --- | --- | --- | --- | --- |
  | 1993 | +0.65 | +0.73 | +0.82 | +0.69 | +0.49 | +0.44 |
  | 2001 | +0.75 | +0.84 | +0.94 | +0.79 | +0.56 | +0.51 |
  | 2015-08 | +0.77 | +0.97 | +1.28 | +1.20 | +0.69 | +0.25 |

  The net portfolio is below `crypto-vix-calm` on each span: +0.65 against +0.69 from 1993, and +0.77 against +1.20 from August 2015. The fixed-weight mixes beat the best sleeve from 1993 and from 2001, so the gap is in the moving weights and their costs, about 0.08 of Sharpe ratio.
- **The futures sleeve is not a separate premium here.** From August 2015, the daily correlation of `time-series-momentum-futures-long` with `equity-premium-timing` is +0.58 (+0.49 from 2001). The trend sleeve holds ES and NQ long in most years, so much of its risk is the equity sleeve's. Each of them has a correlation of about +0.1 with `crypto-vix-calm`.
- **Inverse volatility still starves the best sleeve.** The final weights are 64% `time-series-momentum-futures-long`, 27% `equity-premium-timing` and 9% `crypto-vix-calm`. The trend sleeve has the lowest volatility and, from 2015, the lowest Sharpe ratio (+0.25). Crypto has the highest Sharpe ratio and the smallest weight. In the parent, in the sibling and here, the equal mix beats the inverse-volatility one.

## What it did without

- A portfolio spec has no `family` field, so the harness counts this unit's trials alone. The description names the family, as `cross-asset-daily-invvol-earning-sleeves` does.
- A portfolio spec has no `source` field, so the run has no split at the sources' sample ends.
- The futures roll unadjusted (#464), so the trend sleeve's returns hold the roll jumps.
- No buffer (#1640): with a monthly cadence the cost share was already small.

## Literature

No new issue. Maillard, Roncalli and Teïletche (2010) is reviewed in `docs/literature/equal-risk-contribution.md`. Moskowitz, Ooi and Pedersen (2012) and the other sleeves' sources are covered by their write-ups.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.65 to +0.65, the maximum drawdown from 17% to 17%, and the turnover from 0.64% to 0.62% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.
