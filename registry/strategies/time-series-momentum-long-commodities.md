# Long-only time-series momentum in commodity ETFs

A revision of `time-series-momentum-long-nofut` (draw-1204092248), a new trial in the family `time-series-momentum`. The rule stays the same. Only the market changes: five commodity sector ETFs in place of nine equity, bond, gold and FX instruments.

## In brief

- **Claim:** Long-only 12-month trend earns an excess over bills in commodities, where it can't ride an asset's drift.
- **Rule:** Each month, hold each of GLD, SLV, DBA, DBB and DBE long if its 252-day return is positive, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Sharpe +0.25 and +4.2% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 38%; rejected.

## What failed in `time-series-momentum-long-nofut`

`time-series-momentum-long-nofut` is now `rejected` under decision rule version 6 (#1562). Its deflated Sharpe ratio over the excess over bills is 0.875, below 0.95. Its write-up names the cause: a long-only trend rule in equities and bonds earns mostly those assets' own drift, and the timing adds little. Its excess Sharpe ratio (+0.46 in 2008–2026) trailed a passive 60/40 SPY/TLT book (+0.63). When an asset rises on average, a rule that holds it most of the time earns that rise, and the bills it holds in downtrends cost it part of that rise.

Commodities are where that cause is weakest and the trend is strongest:

- A spot commodity has no risk premium of its own like an equity's. Gorton and Rouwenhorst (2006, `docs/literature/commodity-futures-facts.md`) find the premium in the futures, and a rule that holds a commodity in uptrends only can't earn it by holding most of the time. So any excess here must come from the timing.
- Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) find time-series momentum in every commodity sector they test, and among their strongest results.
- Commodity ETFs have long bear markets (2008–2009, 2011–2015 for metals, 2014–2016 and 2020 for energy) that a 12-month trend rule should step out of.

The parent's first fix stays: no continuous futures. The five ETFs are bullion trusts (GLD, SLV) and Invesco's DB funds (DBA, DBB, DBE), which roll on an optimum-yield schedule and are traded on NYSE Arca. USO is left out: it rolls the front month and lost most of its value to contango in 2009 and 2020, the roll drag that `time-series-momentum` failed on.

## The claim

At the start of each month, hold long each of GLD, SLV, DBA, DBB and DBE whose return over the last 252 weekday bars is above zero, weighted inversely by its 63-bar volatility and capped at 25% each. The rest earns three-month Treasury bills. This earns an excess over bills after costs and UK tax that passes the deflated Sharpe ratio, because in commodities the trend rule is not riding a drift.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) explain 12-month trend persistence by under-reaction to news, then delayed over-reaction. In commodities there is a physical cause as well: supply responds to price slowly (a mine, a field or a harvest takes months to years), so a shortage or a glut lasts, and its price trend lasts with it. Inventory runs down in a shortage, which steepens backwardation and adds roll yield to a long position in an uptrend (Gorton and Rouwenhorst 2006).

Those who lose to it are passive holders of commodity indices, who sit through multi-year drawdowns of 50% or more, and hedgers who pay to sell forward through a trend.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). The main source: sample end 2009, published 2012, as the parent's spec records them.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing (`docs/literature/century-of-trend-following.md`).
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? (`docs/literature/time-series-momentum-is-it-there.md`), on the long leg and the drift.
- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures (`docs/literature/commodity-futures-facts.md`).

## The exact rule

- Tickers: `GLD`, `SLV`, `DBA`, `DBB`, `DBE`, from Yahoo Finance. GLD starts in 2004, SLV in 2006, the DB funds in 2007.
- Horizon: `monthly`.
- Parameters: `lookback: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`, as in the parent.
- Condition: `return(price(days=weekdays), lookback) > $zero`.
- Sizing: `inverse_volatility` over `vol_window`, `side: long`, `cap: max_weight`. The rest is in bills.
- Benchmark: `cash` (`DTB3`), as in the parent.

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs and UK tax, a Sharpe ratio of about +0.3 to +0.5, a maximum drawdown under 30% (against the near 50% of an equal-weight book of the five), costs well under a third of the gross Sharpe ratio, and a verdict of `paper trade` or better.

Refuted if the mean excess over bills after costs and tax is at or below zero, if the deflated Sharpe ratio fails 0.95, or if the costs take more than a third of the gross Sharpe ratio. The earlier commodity ETF trend rules (`commodity-etf-trend-filter`, Sharpe +0.24; `commodities-etf-momentum`, +0.28) suggest the edge in these five ETFs may be small.

## The result

The test: `scripts/backtest.py time-series-momentum-long-commodities`, on Yahoo Finance daily bars from 2005-12-02 to 2026-12-03 (5,283 periods, 21 years), rebalancing monthly. GLD trades from the start, SLV from 2006 and the DB funds from 2007, as each has 252 bars of history. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.273 against the level 0.95, over the 15 trials of the family `time-series-momentum`. StepM does not reject zero alpha at a 10% family-wise error rate. The other gating checks passed: the mean excess after costs and UK tax is +0.000108 a period over `cash`, and the costs take 10% of the gross Sharpe ratio, within Carver's limit of a third.

| Metric | `time-series-momentum-long-commodities`, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +140.5% | +45.0% |
| A year | +4.3% | +1.8% |
| Volatility | 11.8% | 0.2% |
| Sharpe ratio | +0.26 | n/a |
| Max drawdown | −38.2% | 0.0% |

The mean gross exposure was 55.8%, and the book held something 88.6% of the time. Turnover was 0.8% a period, and costs summed to 15.1% of capital over 21 years.

**After the source.** The split is at Moskowitz, Ooi and Pedersen's sample end, 2009-12-31. Before it (1,027 periods) its net Sharpe ratio was +0.30; after it (4,256 periods) it was +0.45, with a mean excess over bills of 0.000140 a period against 0.000055 before. The edge did not fade after the source; it was larger. But it is still too small for the deflated Sharpe ratio over 15 trials.

**The thesis did not hold.** The excess over bills is positive and the costs are low, as expected. But the Sharpe ratio (+0.26) is at the bottom of the expected range, the drawdown (−38.2%) is over the 30% limit, and the DSR fails. The competitor check shows that holding GLD alone earned 0.000254 a period more. The five ETFs share one large common factor in 2008 (all fell together after a 12-month uptrend), and a monthly 12-month rule exits only after a large part of such a fall. So the drawdown is not the near 50% of passive commodities, but it is not small either. The result agrees with the earlier commodity ETF trend rules (`commodity-etf-trend-filter` +0.24, `commodities-etf-momentum` +0.28): in these five ETFs, trend timing earns little above bills.

## What it did without

- **Futures.** The DB funds hold futures and roll them on an optimum-yield schedule, but they cover only five sectors with a short history (from 2007). Moskowitz, Ooi and Pedersen use 24 commodity futures from 1985. A wider, longer set of back-adjusted commodity futures would test the rule on the cross-section the source used.
- **Collateral yield.** The DB funds earn bills on their collateral inside the fund, so a held DB fund earns roughly bills plus its futures' excess return. The harness doesn't separate the two.
- **A shorter lookback.** The rule kept the parent's 252-bar lookback so that only the market changed. A faster lookback could exit 2008 earlier, but it is another trial in the family.

## Literature issues opened

- None: Moskowitz, Ooi and Pedersen (2012), Hurst, Ooi and Pedersen (2017), Huang et al. (2020) and Gorton and Rouwenhorst (2006) are already reviewed in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.11% | +4.15% |
| Sharpe ratio, net | +0.245 | +0.248 |
| Maximum drawdown | -38.5% | -38.5% |
| Costs, of capital | 17.1% | 15.4% |
| Deflated Sharpe ratio | 0.081 | 0.083 |

The verdict does not change.
