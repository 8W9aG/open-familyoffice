# Volatility-managed XRP and Stellar, measured and rebalanced hourly

Draw `draw-1211082956`: an explore draw for an hourly strategy in the crypto market. Its suggestions put XRP-USD and XLM-USD first, because no strategy holds them hourly. I wrote this thesis before any test.

## In brief

- **Claim:** Measured hourly, a volatility target raises the Sharpe ratio of XRP and Stellar over holding them, but adds nothing at the same exposure.
- **Rule:** Each hour, hold XRP-USD and XLM-USD by inverse 168-hour volatility, scaled down to 40% volatility, keeping a position within 25% of its target, else bills.
- **Result:** Sharpe -0.04 and -8.3% a year, against bills' +2.9% a year, from 2019 to 2026, with a drawdown of 75%; rejected.

## The claim

`crypto-vol-managed-hourly`'s rule, moved without a change from Bitcoin and Ether to XRP and Stellar, gives a higher net Sharpe ratio and a smaller drawdown than holding the two coins in equal halves. But the gain comes only from the lower exposure. The rule doesn't beat buy and hold at the same exposure, because on these two coins a rally raises the volatility more than a fall does, so the scale cuts the position after gains.

## The mechanism

- **The volatility of a coin persists, and its return doesn't rise with it** (Moreira and Muir 2017). A scale by the inverse of the recent volatility holds less in the turbulent weeks. Those weeks hold most of the risk, but not most of the return. So the Sharpe ratio rises, and the deep falls of these coins become shallower. The holder who loses to the rule is the one who keeps the full position through a crash.
- **The inverse asymmetry works against the timing** (Baur and Dimpfl 2018). In most smaller coins, a gain raises the next day's volatility more than a loss of the same size. Their GARCH asymmetry term is −0.274 for XRP and −0.124 for Stellar, and their quantile measure is −0.31 and −0.53. Bitcoin and Ether were the exceptions. On XRP and Stellar, a volatility scale then cuts the position after a rally more than after a crash. That works against momentum, so the scale should add no return over a fixed position at the same mean exposure.

## The sources

- Moreira and Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4), reviewed in `docs/literature/volatility-managed-portfolios.md`. Its sample ends in 2015, and it was published in 2017. The spec gives these dates, so the backtest is split at the sample end. Both coins' Coinbase bars start in 2019, so the whole span is after the source.
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, reviewed in `docs/literature/asymmetric-volatility-cryptocurrencies.md`. Its data end on 8 August 2018, and it was published in December 2018. Only 2 of its 20 coins are significant at 5%, and XRP and Stellar are not among them (p = 0.14 and 0.11). So the second half of the claim rests on weak evidence, as the review says.
- `crypto-vol-managed-hourly`'s write-up. On Bitcoin and Ether, the hourly rule earned a Sharpe ratio of +0.78, and a mean excess a period over buy and hold at the same exposure of −0.000012.

**Hindsight.** I read the records of the `crypto-vol-managed` family and of the other hourly crypto units before I wrote this. I didn't read any price of XRP or Stellar. This is a new trial in the `crypto-vol-managed` family, and the spec names that family.

## What the dependency graph says

Neither coin has a ticker report in `docs/tickers/`, and `registry/graphs/all.json` and `suggested-edges.json` hold no edge into XRP-USD or XLM-USD. The thesis uses no edge.

## The exact rule

- **Data:** Coinbase Exchange's hourly bars of XRP-USD and XLM-USD. Both are regulated Coinbase pairs with the coinbase-advanced-us fees and range-estimated spreads.
- **When it acts:** each hour.
- **Weights:** the two coins, weighted by the inverse of the volatility of their hourly returns over the last 168 bars (one week).
- **Volatility target:** scale the book down to 40% a year, on the same 168 bars, never up. The rest is in three-month bills.
- **Buffer:** keep a held position while its target is within 25% of its drifted weight.
- **Parameters:** `vol_window: 168`, `target_vol: 0.40`, `buffer: 0.25`, the values of `crypto-vol-managed-hourly`. None is tuned.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for the family, so that the records compare.
- **A gap in XRP.** Coinbase suspended XRP trading from January 2021 to July 2023, after the SEC's suit against Ripple. The harness holds no coin with no bar, so that half of the book is in bills or in Stellar in those months. A US holder on Coinbase had the same restriction.

## The result expected, and what refutes it

Expected:

1. A net Sharpe ratio above that of the two coins held in equal halves over the same span.
2. A maximum drawdown smaller than theirs.
3. A mean excess a period over buy and hold at the same exposure of zero or below.

The first half of the claim is refuted if (1) or (2) fails. The second half is refuted if the mean excess over buy and hold at the same exposure is above zero. That would mean the scale times these coins well in spite of the asymmetry. A pass against bills alone doesn't support the claim, because the label is against bills.

## The result

The test: `scripts/backtest.py crypto-vol-managed-altcoins-hourly --family`, on Coinbase Exchange's hourly XRP-USD and XLM-USD from 2019-02-08 to 2026-12-11 (68,718 hourly periods), with idle cash at the three-month bill rate, the coinbase-advanced-us fees, range-estimated spreads and UK tax. The run also renewed the records of the other members of the `crypto-vol-managed` family, now with 7 trials. Two of them change verdict, from paper trade to rejected: `crypto-vol-managed-hourly` (deflated Sharpe ratio 0.964 to 0.764) and `crypto-vol-managed-trend` (0.965 to 0.789). Each has a dated note. `crypto-vol-managed`, `crypto-vol-managed-variance` and `crypto-vol-managed-variance-30d` stay paper trade, at 0.966, 0.964 and 0.974.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.095 against the level 0.95, over 7 trials. StepM doesn't reject a zero alpha. The mean excess over bills a period is −0.000004 after costs and tax. Costs take 90% of the Sharpe ratio before costs, over Carver's limit of a third.

**The first half of the thesis is refuted.** The 1/N column below holds the two coins in equal halves, rebalanced each hour, with no costs and no tax, from the same bars and over the same hours. I computed it from the local store, because the record's benchmark is cash. Its Sharpe ratio is +0.56, and the rule's is −0.04 after costs and before UK tax. So expectation (1) fails, even with the costs that the 1/N column doesn't pay. The drawdown is 75% against 80%, so expectation (2) holds, but only by a little.

**The second half of the thesis holds.** The mean excess a period over buy and hold at the same exposure is −0.000029, below zero, as expected (3). The years show where the book fell behind. In the rallies of 2021, 2023 and 2024, the rule earned 36%, 31% and 13%, and the 1/N column earned 125%, 120% and 212%. In the falling years 2019, 2022, 2025 and 2026, it lost about as much as the coins, because its scale holds a 43% volatility in every year, also in a crash.

| Metric | This rule, net | 1/N of the two, gross | XRP-USD, gross | XLM-USD, gross |
| --- | --- | --- | --- | --- |
| A year | −8.3% | +17.5% | +11.1% | +1.5% |
| Volatility | 43.8% | 80.9% | 88.0% | 100.4% |
| Sharpe ratio, over bills | −0.04 | +0.56 | +0.47 | +0.49 |
| Max drawdown | −74.7% | −79.6% | −80.6% | −91.0% |
| Mean gross exposure | 61.7% | 100% | 100% | 100% |

| Year | This rule | 1/N of the two | This rule's volatility |
| --- | --- | --- | --- |
| 2019, from February | −39.9% | −48.3% | 43.2% |
| 2020 | +84.9% | +100.2% | 47.3% |
| 2021 | +36.0% | +125.0% | 44.0% |
| 2022 | −57.5% | −44.1% | 43.1% |
| 2023 | +30.9% | +120.3% | 42.6% |
| 2024 | +13.4% | +211.5% | 43.6% |
| 2025 | −19.3% | −24.7% | 43.3% |
| 2026, to 11 December | −34.0% | −47.4% | 43.2% |

**The asymmetry, measured here.** I split each coin's hourly log returns into 7-day blocks, and compared the change in the next block's log volatility after an up block and after a down block. On XRP, the change is +0.018 after an up block and −0.024 after a down block (t = 0.7, 280 blocks, with the suspended months left out). On Stellar, it is +0.009 and −0.006 (t = 0.4, 406 blocks). Both signs agree with Baur and Dimpfl: a gain raises the volatility more than a loss does. Neither is significant. So the asymmetry is weak, and it doesn't explain all of the shortfall alone. The years explain more: a coin that rose threefold in a few weeks, as XRP did late in 2024, gave its whole year in hours when its volatility was high, and the scale held a small part of it then.

**After the source.** The whole span is after Moreira and Muir's sample end, 2015-12-31. The `after the source` check gives a Sharpe ratio of +0.02 before bills are taken off, and a mean excess over bills below zero. So the rule earned no premium after the source.

**A correction to the rule's text.** The thesis says that the harness holds no XRP in the suspended months, because there are no bars. That is wrong. Coinbase serves a bar each hour in those months, at 4 closes in all, and the data-quality check finds one run of 21,413 equal closes. A flat XRP has a volatility near zero, so the inverse-volatility weight puts most of the book on it, and the 40% target can't scale a book that doesn't move. I didn't measure how the book was split in those months. The rule's return in 2022, −57.5%, shows that it held Stellar for much of that year.

## What it had to do without

- **Real spreads and fees.** The spreads are estimated from each bar's range, and the fees are Coinbase's Intro tier, 0.5% maker and 0.9% taker. Costs took 90% of the Sharpe ratio before costs. A lower fee tier would help, but it would not close the gap to the 1/N column, which had a Sharpe ratio of +0.56 against the rule's −0.04.
- **XRP in 2021 to 2023.** The rule had no real XRP in those months, and the flat bars distort its weights. A rule that leaves out a coin with no volatility would be a cleaner test.
- **A short span.** Both coins start on Coinbase in 2019, so the test covers about eight years and two cycles.

## Literature issues

None opened. Moreira and Muir (2017) and Baur and Dimpfl (2018) are reviewed in `docs/literature/`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.04 to +0.07, and the largest drawdown goes from 68.8% to 65.1%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
