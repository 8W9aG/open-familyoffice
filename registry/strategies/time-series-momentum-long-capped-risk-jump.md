# Time-series momentum, long only and capped, with a cut when an asset's volatility jumps

A revision of `time-series-momentum-long-capped-risk-fast` in the `time-series-momentum` family, drawn as `draw-1225083704` (commodities, monthly, revise). This thesis was written before any test.

## What failed in `time-series-momentum-long-capped-risk-fast`

It estimated each asset's volatility over 63 weekday bars in place of 252. It was rejected. Its net Sharpe ratio was +0.56, below the +0.61 of `time-series-momentum-long-capped-risk`, and its drawdown was −22.4%, deeper than the −20.7% that its thesis named. Its write-up gives two causes:

1. **The cap hides the volatility.** The risk target asks for `0.40 / σ / 6`, which is over the cap of a third whenever σ is below 20%. So the share of a quiet asset does not move when its volatility goes from 8% to 16%. In 2008 the quiet assets stayed at their cap as the crisis began.
2. **A fast estimate also raises shares.** After a calm spell, a 63-day volatility is below a 252-day one, so the book held larger shares just before a shock. From 2020-02-15 to 2020-04-30 it lost 16.0%, against 15.2% with the slow estimate.

Two sibling trials cut the 2008 loss in other ways. `time-series-momentum-long-capped-risk-sixth` halved the cap (Sharpe ratio +0.64, drawdown −18.6%), and so held less in every month. `time-series-momentum-long-capped-risk-exit` added a one-month exit (+0.48, −15.6%), and paid for it in whipsaw.

## The claim

When each capped share is cut in proportion to the rise of the asset's 63-day volatility over its 252-day volatility, and is never raised, the book's drawdown is no deeper than −20.7%, at a net Sharpe ratio no lower than +0.61.

## The mechanism

Volatility clusters, so an asset that has just become more volatile than its own past year is likely to stay so for the next month. Its expected return does not rise in step (Moreira and Muir). So its share should fall when its volatility jumps. The cut comes after the cap, so it also reaches an asset that sits at the cap, which is cause 1. The factor is at most 1, so a calm spell never raises a share above what the slow estimate gives, which is cause 2.

Nobody pays the rule for the cut. It moves risk out of the months where a unit of risk earned least. The trend part earns from investors who react slowly to news, as in the parent. The rule loses to a holder who stays in full when a shock reverses at once, as in April 2020, because the 63-day volatility stays high for a quarter after the shock.

There is a reason to doubt it. Cederburg, O'Doherty, Wang and Yan find that scaling by past volatility helped about as many of 103 equity strategies as it hurt. Momentum strategies were the exception: the scaled version had the higher Sharpe ratio in 9 of 9. In this repo, `commodity-etf-vol-managed` applied the same kind of factor to six commodity funds with no trend filter, and its Sharpe ratio did not beat 1/N's.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the 12-month signal, and the risk target of 40% for each asset over all N. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Moreira and Muir (2017), reviewed in `docs/literature/volatility-managed-portfolios.md`: less risk after volatile months. Their factor is an inverse variance, and it can lever up. This one is a ratio of volatilities, and it cannot.
- Cederburg, O'Doherty, Wang and Yan (2020), reviewed in `docs/literature/volatility-managed-portfolios-reply.md`: the doubt above, and the exception for momentum.

**Hindsight.** The cut was chosen after the family's losses in 2008 and 2020 were known, so the drawdown test is partly in sample. The deflated Sharpe ratio counts the family's trials, but it does not remove this choice.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `TLT`, `GLD` or `EURUSD` (section 4 of each report in `docs/tickers/`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- An asset whose return over the last 252 weekday bars is at or below zero is in bills.
- Any other asset gets `target_vol / σ252 / 6`, where `target_vol` is 0.40 and σ252 is its annual volatility over the last 252 bars. The share is capped at a third, and the book's gross is capped at 1. This is `time-series-momentum-long-capped-risk`.
- Then the share is multiplied by σ252 / σ63, clipped at 1, where σ63 is the asset's volatility over its last 63 weekday bars. The cut part is in bills.

Parameters: `lookback: 252`, `vol_window: 252`, `long: 252`, `short: 63`, `third: 0.3333`, `zero: 0`, `target_vol: 0.40`, `one: 1`. The two windows are the two that the family has already used, and no other value was tried. `family: time-series-momentum`. The benchmark is the default, as in the parent.

## The result expected, and what refutes it

Expected: a drawdown of 17% to 20%, a net Sharpe ratio of about +0.62, a mean gross exposure near 60% against 68%, and a smaller loss than −15.2% from 2020-02-15 to 2020-04-30. After more than 35 trials, a pass of the deflated Sharpe ratio is unlikely, so the likely verdict is rejected.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61. These are the two tests that the parent failed.
