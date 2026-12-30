# Crypto Donchian channel at three speeds, forecast-sized with a buffer

Draw `draw-1229122825`: a revise draw for `crypto-range-breakout-channel` (daily, crypto). This unit is trial 4 in `family: crypto-range-breakout`. The three earlier trials stay published. This thesis was written and committed before any test.

## In brief

- **Claim:** The mean of the channel signal at three look-backs earns a higher Sharpe ratio after costs than the 60-day signal alone.
- **Rule:** Daily, hold BTC-USD and ETH-USD while the sum of their smoothed 40-, 80- and 160-day channel positions is above zero, sized to 25% volatility, else bills.
- **Result:** Sharpe +1.35 against buy-and-hold's +1.00 from 2016 to 2026, with a drawdown of 26% against 91%; candidate.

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

## The test

`scripts/backtest.py crypto-range-breakout-channel-speeds`, on Coinbase Exchange's daily bars from 2016-02-05 to 2026-12-28 (3,980 days). Idle cash earns the three-month bill rate. Fills pay Coinbase's fee and half the spread estimated from each day's range. The rule was run once, with the values that the thesis gives. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's gap over the benchmark is after UK tax.

## The result

**Candidate.** It passes every gating check but one. The deflated Sharpe ratio is 1.000 over the family's 4 trials, StepM rejects zero alpha, and the drawdown is 26.2%, under the cap of 50%. The excess after costs and tax fails: the monthly Sharpe ratio over bills beats buy and hold's by 0.0076, with a one-sided p of 0.44, and the check needs 0.10.

| Metric | This rule | Buy and hold |
| --- | --- | --- |
| Return a year | +33.3% | +56.8% |
| Volatility | 21.4% | 75.8% |
| Sharpe ratio | +1.35 | +1.00 |
| Maximum drawdown | −26.2% | −90.5% |
| Turnover a day | 1.04% | – |
| Costs' share of the Sharpe ratio before costs | 15% | – |
| Mean gross exposure | 23.1% | – |

### Against the family, on the same days

The records start and end on different days. So this table takes the 3,967 days that all four share, 2016-02-05 to 2026-12-15. It gives the mean daily return over bills, divided by its standard deviation, for a year of 365 days. That is a little below the record's own figure.

| Rule | Sharpe ratio, all days | To 2023-04-17 | From 2023-04-18 | Maximum drawdown |
| --- | --- | --- | --- | --- |
| Three speeds (this rule) | 1.34 | 1.82 | 0.30 | −26.2% |
| `crypto-range-breakout-channel-sized` (trial 3) | 1.30 | 1.65 | 0.57 | −26.0% |
| `crypto-range-breakout-channel` (trial 2) | 1.05 | 1.35 | 0.20 | −61.4% |
| `crypto-range-breakout` (trial 1) | 0.91 | 1.27 | −0.26 | −68.7% |
| Buy and hold | 0.93 | 1.22 | 0.13 | – |

## Did the thesis hold?

**By its own test, yes. As evidence, no.** The Sharpe ratio is above trial 3's on the same days, the drawdown is under 50%, and turnover fell from 1.11% to 1.04% a day. So the result that would refute the thesis didn't occur. But the gain is too small to tell from chance:

- **The gap is noise.** It is +0.035, and a paired bootstrap with blocks of 60 days gives a 95% range of −0.18 to +0.25. The two rules' daily returns have a correlation of 0.94, so three speeds of one price add little that the 60-day channel didn't have.
- **The gain is all before the source.** To 2023-04-17 the three speeds lead by 0.17. From 2023-04-18 they trail by 0.27 (95% range −0.76 to +0.15). In 2026 to 15 December this rule lost 1.6%, and trial 3 gained 8.9%.
- **It didn't fix the check that it set out to fix.** The monthly gap over buy and hold moved from +0.0071 to +0.0076.

Against the unit that the draw named, `crypto-range-breakout-channel`, the rule does better: the drawdown fell from 61% to 26%. But trial 3's sizing had already done that. The number of look-backs didn't.

**After the source.** In the record, the Sharpe ratio after 2023-04-18 is +0.55 against the benchmark's +0.27, and the mean excess is −0.011% a day. That figure doesn't take off the bill rate, so it is above the +0.30 in the table. The edge over buy and hold is much smaller than before the date (+1.85 against +1.31).

## Its family's trials

This is the family's fourth trial, so the three earlier members were rerun as of their own records' times, and their records now count 4 trials. Each keeps its verdict, candidate.

## What it had to do without

- **Quoted spreads.** The spread is estimated from each day's range (`wanted: crypto-quoted-spreads`). Costs take only 15% of the Sharpe ratio before costs, so better spreads can't change the verdict.
- **More markets.** Carver's gain from blending comes with about 100 instruments. This rule holds two coins that move together, and both are survivors (#663).
- **More time.** With 131 months, the monthly check needs a much larger gap than this family has shown.

## Literature

No new issue is needed. `docs/literature/advanced-futures-trading-strategies.md` covers Carver (2023). Brock, Lakonishok and LeBaron (1992) is #1269, and Liu and Tsyvinski (2021) is #1158.
