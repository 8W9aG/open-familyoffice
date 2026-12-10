# Long-only commodity trend with a volatility target

## What failed in `time-series-momentum-long-nofut` and `time-series-momentum-long-commodities`

The draw `draw-1210193808` asks for a revision of `time-series-momentum-long-nofut` in commodities, at a monthly horizon. The family already moved that rule to commodities once, in `time-series-momentum-long-commodities` (GLD, SLV, DBA, DBB and DBE). That unit was rejected:

1. **The drawdown.** Its maximum drawdown was −38.2%, over its own limit of 30%. Its write-up says why: the five ETFs share one large common factor, they all fell together in 2008 after a 12-month uptrend, and a monthly 12-month rule exits only after a large part of such a fall.
2. **The deflated Sharpe ratio.** Its Sharpe ratio was +0.26, and its DSR was 0.273 over the 15 trials of the family then.

The faster signal was tried in `time-series-momentum-commodities-vote` (a vote of 1-, 3- and 12-month trends). It did worse: Sharpe +0.15 and a drawdown of 52%. So this revision keeps the 12-month signal and changes only the sizing.

## The claim

The 2008 fall came with a jump in the volatility of all five ETFs at once. A target on the book's volatility reads that jump, so it cuts the book's exposure as the fall starts, before the 12-month trend turns. With the same five ETFs and the same 12-month rule, a 10% annual volatility target on the book's last 63 bars cuts the maximum drawdown well below the parent's −38%, and does not lower the Sharpe ratio.

## The mechanism

Volatility clusters: a month of high volatility is usually followed by more high volatility. A book scaled to a fixed volatility holds less in such months. Harvey et al. (2018) found that this cuts the left tail and the volatility of volatility in every asset class. For commodities, they found that it does not raise the Sharpe ratio. The trend rule loses most when a trend breaks hard, and a hard break is a volatile one. So the target reduces the positions mostly in the months when the trend rule is late.

Who loses to it: nobody pays the rule directly. The target only moves risk out of the months where commodity returns are most volatile and least rewarded per unit of risk. The trend part earns from the investors who react slowly to news, as Moskowitz, Ooi and Pedersen (2012) say.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). The main source of the rule: sample end 2009, published 2012, as the family's specs record them. The spec's `source` names it, so the backtest is split at 2009.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *The Journal of Portfolio Management* 45(1), 14–33 (`docs/literature/impact-of-volatility-targeting.md`). The source of the target and of its 10% level. Its futures sample ends in 2017, and it was published in Fall 2018.
- `registry/strategies/time-series-momentum-long-commodities.md`, which diagnosed the 2008 drawdown.

## What the dependency graph says

No ticker report (`docs/tickers/<TICKER>.md`) exists for GLD, SLV, DBA, DBB or DBE. The thesis uses no edge of the graph, and the spec names none.

## The exact rule

- Tickers: `GLD`, `SLV`, `DBA`, `DBB`, `DBE`, from Yahoo Finance, as in `time-series-momentum-long-commodities`.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `lookback: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`, and the new `target_vol: 0.10`.
- Condition (`when`): `return(price(days=weekdays), lookback) > $zero`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: max_weight`, and `target_volatility: target_vol`. The interpreter scales the held book down to a 10% annual volatility on its last 63 bars, and never up. The rest is in three-month Treasury bills.
- Benchmark: `cash` (FRED `DTB3`).
- `family: time-series-momentum`.

## The result expected, and what refutes it

Expected: a maximum drawdown under 25% (against −38.2%), a Sharpe ratio at or above the parent's +0.26 (about +0.30), costs well within a third of the gross Sharpe ratio, and a positive mean excess over bills. Harvey et al. found no Sharpe gain for commodities, so the DSR over more than 20 trials of the family will very likely still fail, and the verdict is expected to be `rejected`.

Refuted if the maximum drawdown is not below 30%, or if the Sharpe ratio is below the parent's +0.26.
