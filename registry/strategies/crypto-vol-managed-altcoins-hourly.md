# Volatility-managed XRP and Stellar, measured and rebalanced hourly

Draw `draw-1211082956`: an explore draw for an hourly strategy in the crypto market. Its suggestions put XRP-USD and XLM-USD first, because no strategy holds them hourly. I wrote this thesis before any test.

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
