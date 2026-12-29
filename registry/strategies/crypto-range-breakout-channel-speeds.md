# Crypto Donchian channel at three speeds, forecast-sized with a buffer

Draw `draw-1229122825`: a revise draw for `crypto-range-breakout-channel` (daily, crypto). This unit is trial 4 in `family: crypto-range-breakout`. The three earlier trials stay published. This thesis was written and committed before any test.

## What failed in `crypto-range-breakout-channel`

`crypto-range-breakout-channel` holds BTC-USD and ETH-USD at 50% each while the 15-day mean of the coin's place in its 60-day price range is above the middle, else bills. Its record to 2026-12-15 is a candidate, and it fails two gating checks:

- **Maximum drawdown:** 61.4%, over the cap of 50%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.0163 below the benchmark's (one-sided p 0.65).

Trial 3, `crypto-range-breakout-channel-sized`, sized the same signal by its strength and by volatility. That fixed the drawdown (26.0%). It didn't fix the excess: the monthly gap is +0.0071 with p 0.45, and the check needs p at or below 10%. Trial 3 still rests on one look-back of 60 days.

## The claim

The mean of the channel signal at three look-backs (40, 80 and 160 days) earns a higher Sharpe ratio after costs than the 60-day signal alone, with trial 3's sizing unchanged.

## The mechanism

- **Why trend pays in crypto.** A coin has no cash flows to anchor its price, so news and attention reach buyers slowly and flows persist (Liu and Tsyvinski 2021). Late buyers and sellers who fade a new range pay for it.
- **Why three speeds.** No one knows the length of the next trend. One look-back is right for some trends and wrong for others, and its errors are partly its own. The mean of several look-backs keeps the common part of the signal and averages out part of the error. It also changes the position in steps: when the fast channel turns down and the slow one doesn't, the position shrinks and isn't sold.
- **Against it.** The three signals come from one price, so they are highly correlated, and the gain can be small. The 160-day channel leaves a falling market late. `bitcoin-momentum-horizon-blend` blended three trend horizons on Bitcoin and was rejected, with a drawdown of 73%, but it had no volatility target.

## The sources

- **Main source:** Robert Carver, *Advanced Futures Trading Strategies*, 2023, published 2023-04-18 (`docs/literature/advanced-futures-trading-strategies.md`). Its strategy 9 blends six trend speeds, and it finds that diversification across rules does more than any single rule. It sets weights by diversification and not by backtested Sharpe ratios, so the three speeds get equal weight here. The review states no sample end, so the spec gives none.
- **Speed limit:** the same book drops a rule whose costs are over a third of its Sharpe ratio before costs.
- **The family's root:** Brock, Lakonishok and LeBaron (1992), issue #1269.
- **Crypto trend:** Liu and Tsyvinski (2021), issue #1158.

**Hindsight.** I read the records of trials 1 to 3 on the full history before I wrote this. So only the count of trials in the family guards the full-sample result, and the days after 2023-04-18 aren't unseen by me. I computed no result for any look-back other than the 60 days that those records show.

## What the dependency graph says

Neither coin has a report in `docs/tickers/`. `registry/graphs/suggested-edges.json` has no edge that names either coin. The thesis uses no edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, daily bars from Coinbase Exchange.
- **Channel position at look-back N:** `((price − min) − (max − price)) / (max − min)` over the last N closes. It runs from −1 at the low to +1 at the high.
- **Smoothing:** the mean of that position over N / 4 days, as in trials 2 and 3.
- **Score:** the sum of the three smoothed positions, for N of 40, 80 and 160 (smoothed over 10, 20 and 40 days). The sizing divides a score by its own mean size, so the sum and the mean give the same book.
- **Condition:** the score is above 0.
- **Sizing:** as in trial 3, with no change: forecast weights, 60-day window, 25% volatility target, forecast cap of 2, at most 50% in a coin, and a 10% buffer. The rest is in three-month bills.
- **Benchmark:** buy and hold of the two coins.

The look-backs are set before the test, and no other set is tried. Each is double the one before. A 20-day channel is left out because it trades most, and Coinbase's fee is high. A 320-day channel is left out because it would drop the first 400 days of the sample.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio after costs above trial 3's on the same days, a drawdown under 50%, and turnover under trial 3's 1.11% a day. The monthly gap over buy and hold should grow from +0.0071. I don't expect it to reach p 0.10 with confidence, because 135 months give a wide error.
- **Refuted if** the Sharpe ratio after costs isn't above trial 3's on the same days, or if the drawdown is over 50%.
