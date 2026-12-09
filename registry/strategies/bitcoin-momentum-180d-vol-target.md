# Bitcoin 180-day time-series momentum, scaled down to a 40% volatility

Draw `draw-1204085628`: a revise draw for `bitcoin-momentum-180d` (weekly, crypto), in the `crypto-momentum` family. `bitcoin-momentum-180d` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Scaling Bitcoin's 180-day trend position down when its volatility is high lifts the Sharpe ratio above holding the coin.
- **Rule:** Each week, hold BTC-USD while its 180-day return is above zero, scaled down to a 40% volatility on 90 days, else bills.
- **Result:** Sharpe +1.04 against BTC-USD's +0.96 from 2016 to 2026 on Coinbase's prices, with a drawdown of 51% against 84%; rejected.

## What failed in `bitcoin-momentum-180d`

It held BTC-USD each week while its 180-day return was above zero, and bills otherwise. On Coinbase's prices it is rejected: a net Sharpe ratio of +0.98 against BTC-USD's +0.99 held, and a deflated Sharpe ratio of 0.946, under the level of 0.95, over its family's trials. Its drawdown was 72% against BTC-USD's 84%. So the trend filter cut the drawdown, but it did not lift the Sharpe ratio above holding the coin. While the rule holds BTC-USD, the book takes all of BTC-USD's volatility, which is about 66% a year and changes a lot from year to year.

## The claim

Scaling the held position down when BTC-USD's recent volatility is high raises the Sharpe ratio of the 180-day trend rule above BTC-USD held, and cuts its drawdown more. The trend rule decides whether to hold BTC-USD. The volatility scale decides how much.

## The mechanism

Volatility clusters, and in risk assets high volatility comes with no more return, so a position that falls when volatility rises earns more per unit of risk (Moreira and Muir 2017). Harvey et al. (2018) find this for risk assets, equities and credit, but not for bonds, currencies or commodities. They trace the gain to the leverage effect: volatility rises after losses, so the scaled position falls, which works like momentum. Bitcoin is a risk asset, so the claim is that the same holds. Who loses: holders who keep a full position through crashes, whose high volatility the market doesn't pay for. The risk: Bitcoin's volatility also rises in its rallies, such as in 2017 and 2021, and then the scale cuts the position when the return is high.

## The sources

- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). `docs/literature/impact-of-volatility-targeting.md` reviews it. Its samples end in 2017, and it was published in 2018. The backtest is split at 2018 for the `after the source` check.
- Moreira and Muir (2017), "Volatility-Managed Portfolios", reviewed in `docs/literature/volatility-managed-portfolios.md`.
- Liu and Tsyvinski (2021) for the trend, as `bitcoin-momentum-180d` cites it (#1158).
- `bitcoin-momentum-180d`'s run.

## The exact rule

`bitcoin-momentum-180d`'s rule with one change: a sizing cap on volatility. Each ISO week, hold BTC-USD while its return over the last 180 daily bars is above zero, and bills otherwise. When held, the share is scaled down to a 40% annual volatility, measured on the last 90 daily bars, and never scaled up above a full share. The rest stays in bills. `family: crypto-momentum`. Benchmark: BTC-USD bought and held.

The 40% target and the 90-bar window are not tuned here. They are the values that `crypto-vol-managed` and `time-series-momentum-crypto` already use. This is the one trial of this rule.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above BTC-USD's held and above `bitcoin-momentum-180d`'s +0.98, a drawdown under 60%, and a verdict of candidate.

Refuted if the net Sharpe ratio is not above +0.98, or the deflated Sharpe ratio, over its family's trials, is below the harness's level.

## The result

The test: `scripts/backtest.py bitcoin-momentum-180d-vol-target`, on Coinbase Exchange's daily BTC-USD from 2016-01-19 to 2026-12-03 (3,972 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.959 against the level 0.95, over its family's 7 trials (#1217). StepM doesn't reject a zero alpha. The mean excess over BTC-USD held is −0.000784 a period, so the rule earns less than the coin, but with less risk.

| Metric | This revision, net | `bitcoin-momentum-180d`, net | BTC-USD bought and held |
| --- | --- | --- | --- |
| A year | +42.6% | +51.0% | +57.0% |
| Volatility | 38.7% | 54.6% | 66.5% |
| Sharpe ratio | +1.05 | +0.98 | +0.98 |
| Sortino ratio | +1.61 | +1.50 | +1.45 |
| Max drawdown | −57.6% | −71.5% | −83.8% |
| Deflated Sharpe ratio | 0.959 | 0.937 | |
| Mean gross exposure | 52.1% | 66.1% | 100% |
| Turnover a rebalance | 0.80% | 0.70% | |
| Costs' share of the Sharpe ratio | 9% | 6% | |
| Beta to BTC-USD | 0.46 | 0.67 | 1 |

**The thesis held, narrowly.** The net Sharpe ratio rose from +0.98 to +1.05, above BTC-USD held. The drawdown fell from 72% to 58%, under the 60% that the thesis expected. The deflated Sharpe ratio, 0.959, is above the level of 0.95, but only by 0.009, so one or two more trials in the family could move it below. The volatility scale added little turnover: costs' share of the Sharpe ratio rose only from 6% to 9%. The gain is in risk, not in return: the rule earns 14 points a year less than the coin held.

**After the source.** From 2018, after the end of Harvey et al.'s samples, the Sharpe ratio is +0.61 against BTC-USD's +0.56, with a mean excess of −0.040% a period. Before it, in 2016 and 2017, it is +2.78 against +2.81. So the edge over the coin in the Sharpe ratio held after the source's date, but it is small, and it comes from less risk, not more return.

**The risk named in the mechanism.** Bitcoin's volatility rises in rallies too, so the scale cut the position in some up-moves. That is part of why the return a year fell more than the Sharpe ratio rose.

The family's rerun moved no other member's verdict. Each member's deflated Sharpe ratio fell by less than 0.004 with the seventh trial.

## What it did without

- **A shorter volatility window.** Harvey et al. use an exponentially weighted estimate with a 20-day half-life. This rule takes the 90-bar window that the repo's other crypto specs use, so as not to tune it. The interpreter has no exponentially weighted volatility.
- **Scaling up.** The interpreter scales a book down to the target, never up. So in calm years the book holds BTC-USD at a full share, under the target.
- **Quoted crypto spreads.** BTC-USD's spread is range-estimated (#1175).
- **A cross-section with dead coins.** One surviving coin (#663).

## Literature issues opened

None new. `docs/literature/impact-of-volatility-targeting.md` and `docs/literature/volatility-managed-portfolios.md` review the volatility sources, and #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-09 (draw-1209162107):** `crypto-momentum-cross-section-3w` makes 10 trials in the family. Over 10 trials the deflated Sharpe ratio falls from 0.951 to 0.885, under the level of 0.95, so the verdict changed from candidate to rejected. The new trial's Sharpe ratio, +0.10, is far below the others, so it widens the spread of the family's Sharpe ratios, and the DSR's bar rises with that spread. The rule and the data are unchanged. The Sharpe ratio is +1.04, as #2401's rerun left it.
