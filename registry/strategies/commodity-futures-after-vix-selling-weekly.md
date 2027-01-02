# Commodity futures that funds sold while the VIX rose

## In brief

- **Claim:** A commodity future that funds sold while the VIX rose then earns more for its risk than eight futures held all the time.
- **Rule:** Each week, hold each of eight futures whose managed-money net share is below its level 13 reports ago, if the VIX is above its level 63 days ago, else bills.
- **Result:** Sharpe -0.16 against the eight futures' +0.13 from 2010 to 2026, with a drawdown of 53% against 58%; rejected.

## The claim

When the VIX has risen over a quarter and managed money has cut its net long position in a commodity future over the same quarter, that future then earns more for its risk than the eight futures held all the time. So hold each future only in the weeks after both have happened, and bills otherwise.

## The mechanism

A rise in the VIX tightens the risk limits of financial traders. They sell commodity futures because of their own losses and limits, not because of news about the commodity. Hedgers must then take back price risk that they wanted to pass on. They do so only at a lower price, and the lower price is an expected gain for whoever holds the future next. The losers are the funds that sell under pressure.

The selling is slow to undo. The source finds that the index traders' change in position after a move in the VIX mostly persists over thirteen weeks. So the risk stays with the hedgers for about a quarter, and the pay for it should come over weeks, not hours.

The counter-argument is strong. The VIX also rises when the world economy weakens, and demand for oil, copper and grain then falls. Managed money follows trends, so a cut in its position also marks a falling price, which may go on falling. Gold is bought in stress. In each case the rule buys too early, or buys the wrong thing.

## The sources

- **Cheng, Kirilenko and Xiong, "Convective Risk Flows in Commodity Futures Markets"**, *Review of Finance* 19(5), 2015, pages 1733 to 1781. The draft of March 2014 on the CFTC's website was read. Its data end on 1 June 2011, and its crisis period starts on 15 September 2008. From then, a rise in the VIX of one standard deviation goes with a cut of 0.20 standard deviations in index traders' positions and of 0.12 in hedge funds', and with a rise of 0.16 in hedgers'. Prices fall in the same week. Before the crisis it finds almost no such response. **The paper doesn't test whether prices recover afterwards.** That step is this thesis's own. #3960 asks for the review.
- **Kang, Rouwenhorst and Tang (2020)**, for the general idea that whoever takes the other side of impatient speculators is paid. `silver-hedgers-weekly-trades`, `commodity-hedgers-weekly-trades` and `metals-weekly-reversal-speculators` tested it on one week's trades, and all three were rejected. They traded much of the book each week. This rule differs in two ways: it asks for a rise in the VIX as the reason for the selling, and it reads a quarter, not a week.

`cyclical-commodities-vix-calm` tested the opposite use of the same paper: hold commodities only while the VIX is calm. It was rejected, and it was out of the market while commodities recovered in 2020. The author has read that result, so this thesis isn't blind to those months.

## What the dependency graph says

`registry/graphs/suggested-edges.json` lists no edge into the eight futures. Of the eight, `CL` and `ZC` have a ticker report. `CL`'s report puts its mean daily return at −0.37% in the most stressed of four market conditions, which are fitted on the VIX and the yield curve. That speaks against the thesis, though it is the return during the stress and not after it. The thesis uses no edge.

## The exact rule

- **Universe:** the eight physical commodity futures with a CFTC disaggregated report: `CL`, `GC`, `HG`, `LE`, `SI`, `ZC`, `ZS` and `ZW`.
- **Funds sold:** managed money's net position over open interest, in the newest released report, is below its value 13 reports before.
- **The VIX rose:** FRED's `VIXCLS`, as known then, is above its value 63 daily values before. That is the same quarter.
- **Position:** each future for which both hold is held long, in equal shares, with at most a quarter of the book in each. The rest is in three-month bills.
- **Rebalance:** weekly.
- **Benchmark:** the eight futures held in equal parts.
- The quarter comes from the source's thirteen weeks. No value was tuned, and no other was tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of the eight futures held, with each future held about a quarter of the time.

Refuted if the net Sharpe ratio is not above that of the eight futures held, or if the net return is not above that of bills. The mechanism is also refuted if the return in the weeks held is no better than in random spells of the same length.

## The result

`uv run python scripts/backtest.py commodity-futures-after-vix-selling-weekly` ran one trial, on daily bars from 2010-05-11 to 2026-12-30 (4,187 periods). The CFTC released the first disaggregated reports in May 2010, so the test can't start earlier. The record is `backtests/commodity-futures-after-vix-selling-weekly.json`.

| | The rule, net | The eight futures held |
| --- | ---: | ---: |
| Return a year | −1.1% | +2.5% |
| Volatility | 12.1% | 14.7% |
| Sharpe ratio | −0.16 | +0.13 |
| Max drawdown | −53.2% | −58.3% |

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.256 against the level of 0.95, over 1 trial. StepM does not reject a zero alpha. After costs and tax, the monthly Sharpe ratio is 0.071 below that of the futures held. The drawdown is over the cap of 50%.

- **The timing is worse than chance.** The rule was in the market in 44% of the periods, with a mean exposure of 39% of the book. Random spells of the same length beat it 96% of the time (null p-value 0.96).
- **After the source's data end,** the result is no better. From 1 June 2011 (3,919 periods), the harness's `after the source` check gives a Sharpe ratio of −0.04 against +0.11 for the futures held. That check doesn't take off the return of bills.
- **Costs matter, but are not the whole cause.** They took about 5.0% of capital a year. Before them, the rule earned roughly 3% a year over bills.

These spans are computed from the record's daily returns, over bills. The standard errors are those of a Sharpe ratio near zero:

| Span | Periods | The rule: a year, Sharpe ratio | The futures held: a year, Sharpe ratio |
| --- | ---: | --- | --- |
| 2010 to 2019 | 2,426 | −2.4%, −0.23 ± 0.32 | −1.4%, −0.10 ± 0.32 |
| 2020 to 2026 | 1,761 | −1.3%, −0.09 ± 0.38 | +6.6%, +0.41 ± 0.38 |
| All but February to May 2020 | 4,105 | −0.5%, −0.05 ± 0.25 | +2.3%, +0.16 ± 0.25 |

## Did the thesis hold?

**No.** The net Sharpe ratio is below that of the futures held, the net return is below that of bills, and the weeks held are no better than random ones. Each of the three refutes it.

**The rule held the wrong futures.** After the test, I compared the return of all eight futures in the periods when the rule held at least one with the other periods. They earned 6.7% a year over bills in the first (Sharpe ratio +0.43 ± 0.37) and lost 1.7% a year in the second (−0.13 ± 0.33). So the weeks may have been good ones, though the gap is within the noise. The futures that the rule held in those weeks did worse than the eight together. This agrees with the counter-argument in the thesis: managed money follows trends, and what it has sold over a quarter goes on lagging.

**2020 shows the risk.** The rule was fully invested as the VIX rose in March, and it lost 10.1% on 18 March and 11.4% on 21 April. The fall from August 2011 to April 2020 is its largest drawdown.

The comparison of all eight futures in the held weeks was found after the test. A strategy built on it would be a second trial in this family.

## What the unit had to do without

- **Index traders' positions.** The source finds its largest response in them. The disaggregated report doesn't separate them, so the rule reads managed money, the source's hedge funds.
- **The crisis of 2008.** The source's effect is strongest from September 2008, and the reports for those months came out only in 2010.
- **A quoted spread.** The harness estimates costs from daily ranges, which is probably more than the real spread (#1659).
- **Clean prices in April 2020.** Crude's front month traded below zero on 20 April 2020, and the series moves by −45% on the next bar.

## Datasets that would help

Two entries are under `wanted` in the spec: the CFTC's Supplemental report on index traders, and quotes for the eight futures.

## Literature issues

None is new. #3960 asks for the review of Cheng, Kirilenko and Xiong, and #1107 for that of Kang, Rouwenhorst and Tang.
