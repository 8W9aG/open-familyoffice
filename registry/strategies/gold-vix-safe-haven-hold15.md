# Gold safe-haven timing on VIX spikes, held 15 days

Draw `draw-1203164818`: a revise draw for a daily strategy in the commodities market. It revises `gold-vix-safe-haven`, as a new trial in its family. This thesis is committed before any test.

## In brief

- **Claim:** Gold's safe-haven bid after an equity stress spike lasts about 15 trading days.
- **Rule:** Hold GLD for 15 trading days after each day when the VIX is more than one standard deviation above its 252-day mean, else bills.
- **Result:** Sharpe +0.11 against GLD's +0.49 from 2004 to 2026, with a drawdown of 37% against 46%; rejected.

## The claim

Gold's safe-haven bid after an equity stress spike lasts about 15 trading days (Baur and Lucey 2010). So hold `GLD` for 15 trading days after each day on which the Cboe VIX is more than one standard deviation above its trailing 252-day mean, and hold three-month Treasury bills otherwise. Holding through the whole window, in place of leaving on the first day under the threshold, catches the bid that comes after the spike and cuts the churn around the threshold.

## What failed before

`gold-vix-safe-haven` held `GLD` only on the days when the VIX z-score was above 1. It was rejected: net Sharpe ratio +0.20 against `GLD`'s +0.59, and a deflated Sharpe ratio of 0.822. Its 141 stress spells were 6.4 days long on average, so it left gold well before the paper's 15-day horizon, and each spell paid for an entry and an exit. Costs took 61% of its Sharpe ratio before costs. Its write-up named a fixed 15-day hold as the next trial in this family. This revision makes only that change.

## The mechanism

Baur and Lucey (2010) find that gold is a safe haven after extreme negative stock returns, but only for about 15 trading days, after which the bid fades. Investors who sell equities in a panic move part of the money into gold, and that flow continues for some days after the volatility peak. A rule that holds gold for the full window collects the flow. The investors who sell gold back late, after the bid fades, or who hold it through long flat spells, lose to it. A window also merges spikes less than 15 days apart into one holding, so there are fewer trades.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. Only its citation and summary findings, with the 15-trading-day horizon, were read, as for the first trial. Its sample end was not read, so the spec gives only its publication year. #1079 asks for a full review.
- The 252-day window and the threshold of 1 are kept from the first trial, so the hold is the only change.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Datasets: `fred` / `VIXCLS`.
- Horizon: `daily`.
- Parameters: `window: 252`, `threshold: 1`, `hold: 15`, `zero: 0`.
- Condition (`when`): `mean(gt(zscore(series(fred.VIXCLS), window), threshold), hold) > zero`. That is, the VIX z-score was above 1 on at least one of the last 15 VIX values.
- Signal (`score`): `price`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds, else bills).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: mean gross exposure near 25% to 35%, fewer and longer spells than the first trial, a net Sharpe ratio above the first trial's +0.20, and a maximum drawdown smaller than `GLD`'s.

Refuted if the net Sharpe ratio is not above `GLD` buy-and-hold's, if the deflated Sharpe ratio, counted over the family's two trials, fails 0.95, or if the mean excess return over `GLD` after costs and tax is at or below zero. A net Sharpe ratio not above the first trial's +0.20 would show that the hold adds nothing.

## The result

The test: `scripts/backtest.py gold-vix-safe-haven-hold15`, on Yahoo Finance daily `GLD` bars and FRED `VIXCLS` from 2004-11-22 to 2026-12-01 (5,541 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. Then `--family` reran `gold-vix-safe-haven`, so that its record counts the family's two trials. Its verdict stays rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.611 against the level 0.95, over 2 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` buy-and-hold after costs and tax is −0.000318 a period.

| Metric | This trial, net | First trial, net | Buy and hold (`GLD`) |
| --- | --- | --- | --- |
| Total | +70.3% | +27.0% | +638.2% |
| A year | +2.4% | +1.1% | +9.5% |
| Volatility | 12.4% | 9.9% | 18.3% |
| Sharpe ratio | +0.11 | −0.03 | +0.49 |
| Max drawdown | −37.1% | −27.0% | −45.6% |

The first trial's column is its record after the family rerun. Its write-up's table gives an older run's Sharpe ratio of +0.20.

Mean gross exposure was 33.8%, against 10.6% for the first trial, and turnover was 1.8% a rebalance, against 3.6%. Costs, summed over the run as a share of capital, fell from 46.2% to 18.8%. They take 21% of the Sharpe ratio before costs, within Carver's limit of a third, where the first trial's took 61%.

**After the source.** Over the 4,002 periods after 2010-12-31, the year Baur and Lucey published, the Sharpe ratio was +0.20 against `GLD`'s +0.41, and the mean excess was −0.019% a period. Before it, the Sharpe ratio was +0.37 against `GLD`'s +0.97. The edge was absent on both sides of the date.

**The thesis did not hold.** The hold did what it was meant to do to the trades: exposure rose to a third, turnover halved, and costs fell from 61% of the gross Sharpe ratio to 21%. The net Sharpe ratio rose from the first trial's recorded −0.03 to +0.11, though not above the +0.20 that its write-up states, which the thesis named as the bar. But each refutation holds: the net Sharpe ratio is far below `GLD`'s, the deflated Sharpe ratio fails, and the mean excess over `GLD` is below zero. The drawdown, −37.1%, is smaller than `GLD`'s but larger than the first trial's, because the rule now holds gold for longer after each spike, and so through more of its falls. A rule that holds gold a third of the time can't beat holding it all the time while gold's drift is +9.5% a year, unless gold earns much more in the held windows, and it did not.

## What it did without

- **The full paper.** Only the citation and summary findings of Baur and Lucey (2010) were read, so the spec gives no sample end. #1079 asks for a full review.
- **Equity return triggers.** The paper conditions on extreme negative stock returns, not on a VIX z-score. That is still untested in this family.
- **Portfolio context.** The paper's safe haven is a hedge beside an equity book. A standalone gold-or-bills rule judged against gold held all the time does not test that role. A portfolio that adds this rule to an equity holding would.
- **A short history.** `GLD` starts in November 2004. The `wanted` entry asks for the LBMA gold price, for earlier stress episodes.

## Literature issues opened

None. #1079 already covers Baur and Lucey (2010).
