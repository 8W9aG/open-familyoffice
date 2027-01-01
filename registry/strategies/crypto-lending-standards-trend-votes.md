# BTC and ETH with two votes, banks' lending standards and the coin's own trend, each quarter

Draw `draw-0101142941`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-lending-standards`. This unit is the second trial of that unit's family. This thesis is committed before any test.

## In brief

- **Claim:** Half a vote for easing banks and half for the coin's own trend beats the bank survey alone and holding both coins.
- **Rule:** Each quarter, each of BTC-USD and ETH-USD gets half its share when net bank tightening fell, and half above its 200-day mean, else bills.
- **Result:** Sharpe +0.88 against 1/N's +0.99 from 2016 to 2026, with a drawdown of 84% against 89%; candidate.

## What failed in the unit that this revises

`crypto-lending-standards` holds `BTC-USD` and `ETH-USD` while the net share of US banks that tighten their business-loan standards (FRED `DRTSCILM`) is lower than in the survey before, and bills otherwise. Its Sharpe ratio was +0.76 against 1/N's +1.02, and its maximum drawdown was 89%, the same as 1/N's. Its write-up found two failures:

1. **It held through falls that started in crypto.** Banks eased through 2018, so the gate was open all year while the coins fell. That gave the worst drawdown. It was open again in three of the four quarters from 2025Q4, and lost money in each.
2. **It missed rebounds that started in crypto.** The survey is about two months old at the start of a quarter. The gate was closed in 2020Q4 and through 2023, when banks still tightened and the coins rose.

Both failures have one cause: the survey can't see a turn that starts in crypto.

## The claim

Each signal gets a vote of half the coin's share. At the start of each quarter, each coin gets half its equal share if banks' net tightening fell since the survey before, and the other half if the coin closes above its own 200-day mean. Bills hold the rest. The claim is that the two votes earn a higher Sharpe ratio than the survey gate alone and than 1/N, with a smaller drawdown than both.

One gate can't repair both failures. With `and`, the rule leaves in 2018 but misses more rebounds. With `or`, it catches the rebounds but holds through 2018 again. Votes give half the share when the two disagree.

## The mechanism

- **The survey vote.** Lown and Morgan (2006) find that lending standards lead business loans and output. When banks stop tightening, investors can finance more risk. This vote is the parent's, unchanged.
- **The trend vote.** Crypto has no cash flows to anchor its price, and news about its adoption and its own lenders spreads slowly. So a fall or a rise that starts inside crypto tends to go on. Liu and Tsyvinski find time-series momentum in cryptocurrencies, and Moskowitz, Ooi and Pedersen (2012) find it in 58 futures markets.

The losers are holders who sell late in a long fall, and buyers who return only when credit and prices have both recovered.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. The project has read its abstract only. It says nothing on crypto.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. Their momentum is over one to four weeks, far shorter than a quarter, so it supports the mechanism and not this horizon.
- Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`). Their sample ends in 2009 and holds no crypto.

No source tests this rule or either vote on crypto at a quarterly horizon. As for the parent, the spec gets no `source`: a split at 2009 or 2012 would call every bar out of sample, though the rule was chosen with crypto's history known.

## What the dependency graph says

The latest build has no usable edge for `DRTSCILM` (`docs/tickers/DRTSCILM.md`, section 4) or for `BTC-USD` (`docs/tickers/BTC-USD.md`, section 4). `ETH-USD` has no report. So this thesis uses no edge, and the spec names none.

## What was known before the test

This isn't a blind test. The revision was chosen from the parent's losses by quarter, so it repairs years already seen. Two earlier units gave a coin's 200-day mean a half vote beside another signal: `crypto-nasdaq-trend-two-votes` (Sharpe +1.15, monthly) and `crypto-baa-trend-votes` (+1.15, weekly). Both beat 1/N over the whole sample, and much of that came from 2018. So a trend vote is known to help in this sample, and the deflated Sharpe ratio, which counts only this family's two trials, understates the search. The useful question is whether the survey vote adds anything to the trend vote.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`.
- Dataset: `fred` / `DRTSCILM`, read as it was public at each bar.
- Horizon: `quarterly`. The rule acts at the start of each calendar quarter.
- Survey vote: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`, the parent's.
- Trend vote, for each coin: `price > mean(price, window)`, with `window: 200` daily bars, the value that both earlier vote units use. Neither parameter is swept.
- Sizing: equal weights, long only. The `scale` is 1 − (1 − survey)/2 − (1 − trend)/2. So each coin holds 1/2, 1/4 or none of the book, and bills hold the rest.
- Family: `crypto-lending-standards`.
- Benchmark: the default, 1/N of the two coins.

## The result expected, and what refutes it

Expected: a net Sharpe ratio near +1.1, and a maximum drawdown near 75%.

The thesis is refuted if any of these holds:

- The net Sharpe ratio is at or below 1/N's, or at or below the parent's on its rerun.
- The maximum drawdown isn't smaller than 1/N's.
- The survey vote adds nothing: the Sharpe ratio is at or below that of the trend vote alone at the same dates. This is computed beside the harness from the stored closes, as a diagnostic, and it isn't a new unit.

## The test

`uv run python scripts/backtest.py crypto-lending-standards-trend-votes`, on Coinbase Exchange's daily bars for `BTC-USD` and `ETH-USD` and FRED's `DRTSCILM` as it was public at each bar. It ran from 2016-04-02 to 2026-12-31 (3,926 periods, 43 calendar quarters). It starts six months after the parent's run, because the trend vote needs 200 bars. It is the second trial of the family. Idle cash earns the three-month bill rate (`DTB3`). The returns below are net of costs and before UK tax.

## The result

**Verdict label: candidate. The thesis is refuted**, because the net Sharpe ratio is below 1/N's.

The look-ahead oracle, the deflated Sharpe ratio (0.996 against 0.95, over 2 trials) and the position check (51.9% mean gross exposure) passed. These failed:

- **StepM:** it doesn't reject a zero alpha at a 10% family-wise error rate.
- **Excess after costs and tax:** the monthly Sharpe ratio is 0.062 below the benchmark's, and the mean excess is −0.0889% a period.
- **Maximum drawdown:** 83.5%, over the cap of 50%.

| | The rule, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Return a year | +40.6% | +68.3% | +55.0% |
| Volatility | 52.9% | 74.8% | not recorded |
| Sharpe ratio | +0.88 | +1.10 | +0.99 |
| Maximum drawdown | −83.5% | −88.0% | −88.7% |

A random rule with the same exposure does as well 42% of the time (exposure null p = 0.419). So the timing isn't distinguishable from luck. The label `candidate` comes from the rule's own Sharpe ratio, which is above zero because the coins rose.

### Each refutation

| Condition | Met? | Figures |
| --- | --- | --- |
| Sharpe ratio at or below 1/N's | **Yes** | +0.88 against +0.99 |
| Sharpe ratio at or below the parent's | No | +0.88 against +0.76; on the 3,910 days that both records hold, +0.84 against +0.67 |
| Drawdown not smaller than 1/N's | No | 83.5% against 88.7% |
| The survey vote adds nothing to the trend vote | No, by 0.02 | +0.89 against +0.87, before costs |

So it improves on the parent, and it still loses to holding the coins. The result also misses what the thesis expected, a Sharpe ratio near +1.1 and a drawdown near 75%.

### Each vote alone

This is my own replay from the stored closes, before costs, and not a harness check. Its two-vote version follows the record (a daily correlation of 0.998). Each Sharpe ratio here is over bills, on 365 days a year, so the record's own daily returns give +0.86 on this scale, not +0.88.

| Sharpe ratio | Both votes | Survey alone | Trend alone | 1/N reset each quarter |
| --- | ---: | ---: | ---: | ---: |
| All days | +0.89 | +0.74 | +0.87 | +1.08 |
| Without 2017 | +0.23 | +0.03 | +0.38 | +0.59 |
| From 2022 | −0.47 | −0.38 | −0.45 | +0.12 |

The survey vote's small gain comes from 2017, when banks eased and the coins rose at once. Without that year, it lowers the trend vote's ratio by 0.15. The split by 2017 is the parent's, and the one from 2022 was made after the result was seen. Both describe the result and test nothing.

### By year

Net returns of the two records, and the harness's benchmark (the two coins, reset each quarter):

| Year | Two votes | Parent | Benchmark |
| --- | ---: | ---: | ---: |
| 2018 | −65% | −77% | −77% |
| 2019 | −32% | −31% | +40% |
| 2020 | +149% | +47% | +391% |
| 2021 | +177% | +192% | +197% |
| 2022 | +1% | +3% | −66% |
| 2023 | +1% | +5% | +122% |
| 2024 | +61% | +102% | +81% |
| 2025 | −47% | −48% | −4% |
| 2026 | −54% | −69% | −45% |

- **2018 was repaired only in part.** Both votes were on in January 2018, near the peak, and the first quarter alone lost 49%. Then the trend vote cut the share. The worst drawdown still runs from 2018-01-13 to 2019-09-26.
- **The rebounds were still missed.** The trend vote helped in 2020. But in 2019 and 2023 the coins turned up inside a quarter, and the rule next acts at the start of the following one. In 2023 it earned 1% against 122%.
- **The turns down were missed too.** From its peak on 2024-12-16, the rule had lost 78% by the end of 2026.

**The likely reason.** A rule that acts four times a year is too slow for both signals here. Crypto's falls and rebounds often take less than a quarter, so a 200-day trend read each quarter buys late and sells late. The earlier units with the same trend vote act each month or each week, and they have higher Sharpe ratios. They differ in their other vote too, so that isn't a clean test of speed.

**The family.** The parent was rerun at its record's own time, so that it counts two trials. Its returns are the same, and its verdict stays candidate.

## What it had to do without

- **A long sample.** 43 quarters gave 43 decisions, and one year, 2017, carries most of the gain.
- **More coins.** Both coins are survivors, and they move together. Until `ETH-USD` was listed in May 2016, `BTC-USD` had the whole equal share, not half.
- **A source on this horizon.** No source tests either vote on crypto by the quarter.
- **A measure of credit inside crypto.** The survey covers loans to firms.

One line of the thesis is wrong. It says that the parent's gate was open in three of the four quarters from 2025Q4. The parent's write-up names four of the five: 2025Q4, 2026Q1, 2026Q2 and 2026Q4. The rule doesn't depend on it.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the supply of dollar stablecoins, as for the parent. It changes daily, so it could show funding inside crypto sooner than a quarterly survey does.

## Literature

Each source has a review or an open issue: Lown and Morgan (2006) is #1628, Liu and Tsyvinski (2021) is #1158, and Moskowitz, Ooi and Pedersen (2012) is in `docs/literature/time-series-momentum.md`. No new issue was opened.
