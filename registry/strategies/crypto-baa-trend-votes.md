# BTC and ETH with two votes, a calm Baa spread and the coin's own trend, checked weekly

Draw `draw-1224043727`: a revise draw for a weekly strategy in the crypto market, which drew `crypto-baa-regime`. This unit is trial 6 of the family `crypto-credit-calm`. This thesis was written before any test.

## In brief

- **Claim:** Giving half the share to the credit gate and half to the coin's own trend beats the credit gate alone.
- **Rule:** Each week, each of BTC-USD and ETH-USD gets half its share for a calm Baa spread and half for a close above its 200-day mean, else bills.
- **Result:** Sharpe +1.15 against 1/N's +1.00 from 2016 to 2026, with a drawdown of 70% against 89%; rejected.

## What failed in `crypto-baa-regime`

Its gate held BTC-USD and ETH-USD only while the 20-day mean of the Baa spread (`fred/BAA10Y`) was at or below its 250-day mean. Its write-up and the two later trials found two failures:

1. **The gate is slow to open.** It was shut in much of the rallies of 2019, 2020 and 2025, so the Sharpe ratio, +0.92, was below 1/N's +0.98.
2. **The gate can't see a fall that starts inside crypto.** The maximum drawdown was 76%, over the verdict's cap of 50%. `crypto-nfci-turn` read wider US financial conditions, and was open for three quarters of 2018, when the coins fell most.

`crypto-baa-turn` changed the gate on the same spread, and `crypto-nfci-turn` changed the US series. Neither passed. The write-up of `crypto-nfci-turn` said that a further trial needs an input that sees stress inside crypto.

## The claim

The coin's own price is the simplest input that sees stress inside crypto. So keep the drawn unit's credit gate as it is, but give it only half of the decision. At the start of each ISO week, each coin gets half of its equal share for each of these that is true:

- the 20-day mean of the Baa spread is at or below its 250-day mean, as in `crypto-baa-regime`;
- the coin's close is above its own mean over its last 200 daily closes.

The rest is in three-month bills. The claim is that the Sharpe ratio is then above both 1/N's and `crypto-baa-regime`'s, and the maximum drawdown is smaller than both.

## The mechanism

The credit vote is the family's. A spread widens when dealers, funds and leveraged traders have less balance sheet, and they cut their riskiest positions first. The trend vote marks a fall that starts in crypto, such as the end of the boom in 2018, which US credit doesn't show. Slow news and forced sales by holders on margin make such a fall last for months. The trend vote also answers the first failure. After a stress, a coin can cross its own mean while the spread is still above its one-year mean, and half of the share is then back in.

A vote of half each is used, not `and` or `or`. An `and` misses more of the recoveries, which was the first failure. An `or` holds the full share through 2018, which was the second.

The losers are the leveraged holders who must sell into a fall, and the holders who wait for calm to buy back.

## What was known before the test

This isn't a blind test. The registry already shows that a 200-day trend vote helped a gate on the same two coins. `crypto-nasdaq-trend-two-votes` uses the same half-and-half votes with the Nasdaq-100 in place of credit, monthly. Its Sharpe ratio was +1.16 against 1/N's +0.98, with a drawdown of 69%. `crypto-real-yield-or-trend-6m` pairs a trend with real yields. Those units are in other families, so this family's deflated Sharpe ratio doesn't count them, and it understates the search. A good result here must also show that the credit vote adds something to the trend vote.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. It finds time-series momentum in the coins, which supports the trend vote. It also finds little exposure to traditional factors, which is a view against the credit vote.
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The mean over about 10 months as a trend filter.
- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4). Cited by the family.
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6). Cited by the family.

This is an unattended run, so no source was read again (#1528). No source tests the two votes together. So the spec sets no `source`, and there is no date to split at.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD, ETH-USD or `BAA10Y`. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) suggests no edge onto either coin. This rule uses no edge.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase's daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Vote A: `mean(series(fred.BAA10Y), smooth) <= mean(series(fred.BAA10Y), year)`, with `smooth: 20` and `year: 250`, the drawn unit's values.
- Vote B, for each coin: `price > mean(price, window)`, with `window: 200` daily closes. This is the common value, and it isn't searched.
- Sizing: equal weights, long only, with no `when`. The `scale` is 1 − (1 − A)/2 − (1 − B)/2, so a coin's share is 1/2, 1/4 or 0 of the book. The parameters `one: 1` and `two: 2` only spell this formula.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`.

## The result expected, and what refutes it

Expected: a mean exposure near 60%, near the drawn unit's 59%. The book should be at most half in for most of 2018 and nearly out in 2022, and at least half in for most of 2019 and 2020. The drawdown should be 55% to 70%, so the cap of 50% is likely to fail still.

Refuted if any of these is true:

- the Sharpe ratio is at or below 1/N's, or at or below `crypto-baa-regime`'s on the same data;
- the maximum drawdown isn't smaller than both of theirs.

A deflated Sharpe ratio below the level 0.95 over the family's six trials refutes it as a candidate.

## The result

The test: `scripts/backtest.py crypto-baa-trend-votes --family`, on daily prices from 2016-02-09 to 2026-12-23 (3,971 periods). Idle cash earns the three-month bill rate, and the result is after costs and before UK tax. The run starts about six months after the family's other long runs, because the trend vote needs 200 closes. The first run of the command stopped with a segmentation fault in the interpreter process, partway through the family. The same command, with one thread for the linear algebra library, then finished, and all the numbers here are from that run.

**Verdict label: rejected.** These checks failed:

- The deflated Sharpe ratio is 0.943 against the level 0.95, over the family's 6 trials.
- StepM doesn't reject zero alpha at a family-wise error of 10%.
- The monthly Sharpe ratio over bills is 0.0040 below the benchmark's (one-sided p = 0.54).
- The maximum drawdown is 70.4%, over the cap of 50%.
- It doesn't qualify for the shared pool: the exposure null's p-value is 0.15.

| Metric | Two votes, net | `crypto-baa-regime`, same days | 1/N of the two |
| --- | --- | --- | --- |
| A year | +60.4% | +48.2% | +55.1% |
| Sharpe ratio | +1.15 | +0.96 | +1.00 |
| Maximum drawdown | −70.4% | −76.7% | −88.7% |
| Mean gross exposure | 59% | 62% | 100% |

The middle column is my own computation from the two records, cut to the same days. Over its own longer run, from 2015-07-28, `crypto-baa-regime` has a Sharpe ratio of +0.94.

- Costs take 9% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover is 0.9% of the book a period.
- Beta is 0.62 to the benchmark. To the market it is 0.70 when the market falls and 0.34 when it rises.
- The alpha after the Fama–French five factors and momentum is +55% a year (standard error 17%). The factors explain 4% of the variance.

By year, computed from the records' daily net returns, with the mean exposure in brackets:

| Year | Two votes | `crypto-baa-regime` | Buy and hold |
| --- | --- | --- | --- |
| 2018 | −46% (38%) | −46% (52%) | −78% |
| 2019 | −1% (34%) | −21% (23%) | +40% |
| 2020 | +116% (57%) | +54% (37%) | +387% |
| 2021 | +144% (93%) | +187% (100%) | +187% |
| 2022 | −33% (13%) | −50% (23%) | −66% |
| 2023 | +80% (83%) | +126% (88%) | +121% |
| 2024 | +35% (79%) | +67% (81%) | +80% |
| 2025 | −17% (40%) | −27% (21%) | −8% |
| 2026 | −33% (52%) | −50% (81%) | −48% |

**The thesis held on its own terms, but not as a candidate.** The Sharpe ratio is above 1/N's and the drawn unit's, and the drawdown is smaller than both. But the deflated Sharpe ratio is below the level, which the thesis named as a refutation as a candidate. The expected shape was partly right. The book was nearly out in 2022, and the drawdown was at the top of the expected range. But the trend vote didn't soften 2018: the loss was the same 46% as the drawn unit's. The worst drawdown ran from 13 January 2018 to 21 April 2020. The book was also only a third in during 2019, not the half that the thesis expected.

### Does the credit vote add anything?

The thesis asked for this. I answered it with a simple simulation of my own, not a harness run. It uses the same closes, days and weekly dates, with no costs and no tax, and it was made after the result was seen. The Sharpe ratios here are over bills, so compare them only with each other:

| Rule, before costs | Sharpe ratio over bills | A year | Maximum drawdown |
| --- | --- | --- | --- |
| Two votes | +1.19 | +68% | −66% |
| Trend vote only, full share | +1.26 | +75% | −63% |
| Credit vote only, full share | +1.00 | +56% | −74% |
| Trend vote, with the credit vote fixed at half of its weight | +1.23 | +58% | −60% |
| Always held | +1.02 | +65% | −88% |

No. The trend vote alone has a higher Sharpe ratio and a smaller drawdown than the two votes. Fixing the credit vote at half of its weight, whatever the spread does, gives a slightly higher Sharpe ratio too. The credit vote alone is no better than holding the coins. So the gain over `crypto-baa-regime` comes from the coin's own trend, and the Baa spread gives nothing that this sample can show. The gaps between these rows are small against the error of a ten-year Sharpe ratio (about 0.3), so they don't show that the credit vote does harm.

This is the sixth trial of the family, and none has passed. The next revision that draws it should not keep a US credit gate. A rule on the coins' own trend belongs to the trend families that the registry already holds.

**The family's rerun.** All five earlier members were rerun on data to 2026-12-23. Each stays rejected.

## What it had to do without

- **A high-yield spread with a long history,** as in the rest of the family. `crypto-credit-calm` records it under `wanted`. The result above gives less reason to buy it.
- **Quoted costs.** The coins' spread is estimated from each bar's range (#1175).
- **Survivors.** BTC and ETH are the two coins that lasted. A trend vote would matter more for coins that failed.
- **More stress.** The sample has two long falls in crypto, 2018 and 2022, and they decide most of the result.

## Literature issues

No issue was opened. Open issues already cover Liu and Tsyvinski (#1158), Faber (#1185), and the family's other sources (#1896, #1897).
