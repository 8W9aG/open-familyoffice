# Long-only commodity trend with a volatility target

## In brief

- **Claim:** A 10% volatility target cuts the drawdown of the long-only 12-month trend rule on five commodity ETFs, at no cost to its Sharpe ratio.
- **Rule:** Each month, hold each of GLD, SLV, DBA, DBB and DBE long if its 252-day return is positive, weighted by inverse volatility with a 25% cap, scaled down to 10% volatility, else bills.
- **Result:** Sharpe +0.26 and +3.8% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 35%; rejected.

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

## The result

The test: `scripts/backtest.py time-series-momentum-long-commodities-vol-target --family`, on Yahoo Finance daily bars from 2005-12-02 to 2026-12-09 (5,287 periods, 21 years), rebalancing monthly. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR US stock costs. The returns are before UK tax. The new trial makes 22 in the family `time-series-momentum`, so every member was run again and its record is in this PR.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.236 against the level 0.95, over 22 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The other gating checks passed: the mean excess after costs and UK tax is +0.000083 a period over `cash`, and the costs take 10% of the gross Sharpe ratio, within Carver's limit of a third.

| Metric | This unit, net | `time-series-momentum-long-commodities`, net | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | +123.7% | +138.7% | +45.1% |
| A year | +3.9% | +4.2% | +1.8% |
| Volatility | 8.9% | 11.8% | 0.2% |
| Sharpe ratio | +0.28 | +0.26 | n/a |
| Max drawdown | −34.5% | −38.2% | 0.0% |
| Worst drawdown in 2008–2009 | −17.4% | −36.0% | 0.0% |
| Return in 2008 | −3.7% | −15.0% | |

The parent's column is its record on the same data. The mean gross exposure was 46.1% (the parent's was 55.8%), and the book held something 88.6% of the time. Turnover was 0.8% a period, and costs summed to 14.2% of capital over 21 years.

**After the source.** The split is at Moskowitz, Ooi and Pedersen's sample end, 2009-12-31. Before it (1,027 periods) the net Sharpe ratio was +0.71, and after it (4,260 periods) +0.42. The mean excess over bills was 0.000124 a period before and 0.000091 after. The edge stayed positive after the source, but smaller.

**The thesis did not hold.** It had two tests:

1. **The Sharpe ratio held.** It is +0.28, against the parent's +0.26. As Harvey et al. found for commodities, the target hardly changed the Sharpe ratio.
2. **The drawdown test failed.** The maximum drawdown is −34.5%, not below 30%. The target did what the mechanism said in 2008: the worst drawdown of 2008–2009 fell from −36.0% to −17.4%, and the 2008 loss from −15.0% to −3.7%. But the largest drawdown of both books is not 2008. It is the slow fall from 2011-04-29 to 2020-03-19, when commodities lost money for nine years with low volatility. A volatility target does not cut a calm, slow loss. The parent's write-up named 2008 as the cause of its drawdown, but on this data the 2011–2020 fall is a little deeper.

The competitor check shows that holding GLD alone earned 0.000284 a period more. Like the family's other commodity members, the rule earns little above bills on these five ETFs.

## What it did without

- **Futures.** As in the parent: the five DB and metal ETFs start in 2004 to 2007, and Moskowitz, Ooi and Pedersen used 24 commodity futures from 1985. The `wanted` entry stays.
- **A daily target.** Harvey et al. scale each day with an estimate from returns to t − 2. This rule scales once a month, on 63 bars, so it reacts late to a jump in volatility inside the month.

## Literature issues opened

None. Both sources have reviews in `docs/literature/` (`time-series-momentum.md` and `impact-of-volatility-targeting.md`).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.80% | +3.84% |
| Sharpe ratio, net | +0.258 | +0.262 |
| Maximum drawdown | -34.8% | -34.8% |
| Costs, of capital | 15.9% | 14.4% |
| Deflated Sharpe ratio | 0.092 | 0.095 |

The verdict does not change.
