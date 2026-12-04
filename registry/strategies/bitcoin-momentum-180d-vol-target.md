# Bitcoin 180-day time-series momentum, scaled down to a 40% volatility

Draw `draw-1204085628`: a revise draw for `bitcoin-momentum-180d` (weekly, crypto), in the `crypto-momentum` family. `bitcoin-momentum-180d` stays published unchanged. This thesis was written before any test.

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
