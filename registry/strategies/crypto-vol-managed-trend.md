# Quarterly volatility-managed BTC and ETH, only while each coin rose last quarter

Draw `draw-1208174942`: a revise draw for `crypto-vol-managed` (quarterly, crypto). `crypto-vol-managed` stays published unchanged. This thesis was written before any test.

## What failed in `crypto-vol-managed`

It holds BTC-USD and ETH-USD at inverse-volatility weights, scaled down to a 40% volatility, and it is a paper trade against bills. Two things failed in its record. Its drawdown was 69%, so the volatility scale did not take it out of the bear markets. It also earned less than BTC-USD held. It held crypto in every period, with a mean gross exposure of 77%. Its own write-up shows a loss of 19% over 2018 and 2019, with a drawdown of 62%.

## The claim

Holding each coin only while its price rose over the last 90 daily bars cuts the drawdown of the volatility-managed book, and raises its Sharpe ratio above `crypto-vol-managed`'s.

## The mechanism

Harvey et al. (2018) trace the gain of volatility targeting in equities and credit to the leverage effect. Volatility rises after losses, so the scaled position falls after losses, which works like momentum. They find no such gain in bonds, currencies or commodities.

Crypto may not have this effect. Baur and Dimpfl (2018) report the opposite for the 20 largest cryptocurrencies: "positive shocks increase the volatility by more than negative shocks". If so, a volatility scale alone cuts the position after rallies and not after falls. It controls risk, but the part that works like momentum is missing. This revision adds that part directly, as a condition on each coin's own past return.

Who loses: holders who keep or add to a falling coin, and buyers who arrive late in a trend. The risk: a rule that acts four times a year is slow. It can miss the first quarter of a recovery, and it can hold through a crash that starts just after a quarter begins.

## The sources

- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). `docs/literature/impact-of-volatility-targeting.md` reviews it. Its samples end in 2017, and it was published in 2018. The backtest is split at the sample end.
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, 148–151. Only the abstract was read. It doesn't state the sample's dates.
- `crypto-vol-managed`'s run and write-up.

**Hindsight.** The registry already has weekly and monthly trend rules on these coins, and I read their results before I wrote this. Some cut the drawdown, and some were rejected, such as `crypto-momentum-90d`, a weekly rule on 90 bars. So this thesis is not blind to the sample, and the split at 2017 is not a clean test of it.

## The exact rule

`crypto-vol-managed`'s rule with one change, a condition on each coin.

- **When it acts:** at the start of each quarter.
- **Condition:** hold a coin only if its return over the last 90 daily bars is above zero.
- **Weights:** the coins held are weighted by the inverse of their volatility over the last 90 daily bars. If one coin passes, it takes the whole book before the scale.
- **Volatility target:** scale the book down to 40% a year on the same 90 bars, never up. The rest is in bills. If no coin passes, the book is all in bills.
- **Parameters:** `vol_window: 90`, `target_vol: 0.40`, `lookback: 90`, `zero: 0`. The lookback is the family's own window and the length of the horizon, so it is not tuned. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for `crypto-vol-managed`, so that the two records compare.

## The result expected, and what refutes it

Expected: a drawdown under 60%, a net Sharpe ratio above `crypto-vol-managed`'s +1.10 in its current record, and a lower return a year, because the book is in bills for part of the time.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s over the same span, or if the drawdown is not smaller. A pass against bills alone does not support the claim, because any rule that held these two coins over this span beat bills.
