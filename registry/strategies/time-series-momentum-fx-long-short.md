# Time-series momentum, long and short, on seven major pairs timed by their excess return

A revision of `time-series-momentum-slow-weights`, from draw-1217035822 (a revise draw in the FX market at a monthly horizon). It is a new trial in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The slow-weights trend rule, held long and short on seven major currency pairs and timed by their excess return, beats bills.
- **Rule:** Each month, hold each of seven major pairs long if its 252-day return plus its mean carry is positive, else short, weighted by inverse volatility.
- **Result:** Return +0.7% a year against bills' +1.8% from 2003 to 2026, with a Sharpe ratio of −0.14 and a drawdown of 25%; rejected.

## What failed so far

- `time-series-momentum-slow-weights` held six assets across markets, long or short on the sign of each one's 252-day return, weighted by inverse volatility over 252 days. Costs took 33% of its Sharpe ratio, over the trading-speed check's limit of a third, and its net Sharpe ratio of 0.48 trailed 1/N, which BTC-USD's rise dominates. Rerun over the family's trials, it was rejected.
- The family's FX trials (`time-series-momentum-long-capped-fx`, `-fx-both` and `-fx-excess`) were all long only and capped at a third. Each earned less than bills, with Sharpe ratios from −0.22 to −0.09. A long-only rule on dollar pairs holds bills when the dollar trends up against a pair, so it uses only half of each trend.
- No trial in this family has held the seven major pairs both long and short, as Moskowitz, Ooi and Pedersen do. `fx-majors-tsmom` (its own family) did, but weekly, in equal shares, and on the spot move only.

## The claim

The slow-weights rule, moved to the seven major dollar pairs and timed by each pair's excess return, earns more than bills after costs. Each pair is held long or short, so the book takes both sides of each trend. FX majors cost little to trade, so costs stay well under a third of the Sharpe ratio, which addresses what failed in `time-series-momentum-slow-weights`. The benchmark is bills, not a 1/N that one coin dominates.

## The mechanism

Moskowitz, Ooi and Pedersen find that each of their 12 currency pairs' past 12-month excess return predicts its next month's. Their explanation is that investors under-react to news at first and over-react later. In currencies, central banks move rates in slow cycles, and official flows and hedgers do not trade to make a profit. A pair's excess return is its spot move plus its carry, the short-rate gap that a forward position earns. The harness pays this carry on each held pair (#1081) and charges it on each short, so the signal must count it too: a pair whose spot is flat but whose carry is high has earned a positive excess return. Who loses: hedgers and official holders who trade against the trend for reasons other than return.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Sample end 2009, published 2012. Their currency leg uses forward returns, so its signal is the excess return, and they scale each position by its volatility.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/currency-momentum.md`, find most currency momentum outside the majors. This is the main reason to expect a weak result here.
- Carver, *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`: costs should take less than a third of the Sharpe ratio.

## What the dependency graph says

No ticker report in `docs/tickers/` covers the seven pairs, so no reported edge predicts them. The rule uses no graph edge.

## The exact rule

`time-series-momentum-slow-weights`'s rule, with its tickers and its signal changed:

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF.
- At the start of each month, each pair's score is its return over the last 252 weekday bars plus its mean carry over the same 252 bars, divided by 100 (carry is in percent a year). This is the score expression of `time-series-momentum-long-capped-fx-excess`.
- Each pair is long if its score is above zero, and short if it is below.
- Weights are inverse to each pair's volatility over 252 bars, at a gross of 1, with no cap, as in `time-series-momentum-slow-weights`.
- Parameters: `lookback: 252`, `vol_window: 252`. No parameter was tuned.

The record starts when a year of each pair's carry is known, in 2003, as `time-series-momentum-long-capped-fx-excess`'s does.

## The result expected, and what refutes it

Expected: a small positive excess over bills after costs, a net Sharpe ratio above 0, and costs under a third of the Sharpe ratio before costs. The family has 28 trials already, so a deflated Sharpe ratio over the level isn't expected, and the likely verdict is rejected.

Refuted if the mean excess over bills after costs is 0 or less, or the net Sharpe ratio is 0 or less.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-fx-long-short --family`, on Yahoo's FX closes from 2003-06-03 to 2026-12-16 (6,130 periods), with idle cash at the three-month bill rate, each pair's short-rate gap earned long and paid short (#1081), and costs. Tax isn't applied, because the rules here don't cover shorts. The record starts in 2003, because the score reads a year of each pair's carry.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.001 against the level 0.95, over the family's 30 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs is −0.000180 a period, and the mean excess over cash is −0.000035 a period.

| Metric | This trial, net | `time-series-momentum-long-capped-fx-excess`, net | Buy and hold (USDJPY only until the others list, #1184) | 1/N of the seven, from each listing | Bills |
| --- | --- | --- | --- | --- | --- |
| A year | +0.7% | +1.0% | +5.2% | −2.3% | +1.8% |
| Volatility | 6.3% | 5.9% | 10.3% | | |
| Sharpe ratio | −0.14 | −0.10 | +0.39 | −1.03 | |
| Max drawdown | −25.1% | −24.8% | −32.4% | −46.4% | |

Mean gross exposure was 100.0%: the book always held every pair, long or short. Turnover was 1.34% a rebalance. Costs came to 7.0% of capital and took 24% of the Sharpe ratio before costs, within Carver's limit of a third.

**After the source (2009-12-31).** Before the split (1,710 periods), the Sharpe ratio was 0.16 against the benchmark's 0.24. After it (4,420 periods), it was 0.14 against 0.74, with a mean excess of −0.000228 a period. The edge did not hold after the source, and it was weak before it too.

**The thesis was refuted.** It named a mean excess over bills after costs of 0 or less, or a net Sharpe ratio of 0 or less, as refutations, and both apply: the book earned +0.7% a year against bills' +1.8%, with a Sharpe ratio of −0.14. Costs were not the problem here, as they were in `time-series-momentum-slow-weights`: they stayed under a third of the Sharpe ratio. The problem is that the trend in the seven majors does not pay. Taking the short side of each trend as well as the long side made the result worse than the long-only `time-series-momentum-long-capped-fx-excess`, not better. This agrees with `fx-majors-tsmom`, `g10-fx-momentum-3m` and the three long-only FX trials in this family, and with Menkhoff, Sarno, Schmeling and Schrimpf, who find most currency momentum outside the majors.

**The family's trial count rose to 30.** `time-series-momentum-long-capped-risk` (draw-1217031001) joined the family on main while this trial ran, so the family has 30 trials. The reruns of the family's members are committed with this trial, and they changed no verdict: every member was rejected before and stays rejected.

## What it did without

- **Forward rates.** The carry comes from monthly OECD three-month interbank rates on FRED, not from each pair's forward discount each day. The `wanted` entry records the forward data.
- **Minor and emerging currencies.** Yahoo's registered pairs are the seven majors, and Menkhoff et al. find most of currency momentum outside them.
- **Tax on shorts.** The tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.68% | +0.67% |
| Sharpe ratio, net | -0.146 | -0.149 |
| Maximum drawdown | -25.1% | -25.3% |
| Costs, of capital | 7.0% | 7.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
