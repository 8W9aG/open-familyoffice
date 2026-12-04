# Long-only time-series momentum in commodity ETFs

A revision of `time-series-momentum-long-nofut` (draw-1204092248), a new trial in the family `time-series-momentum`. The rule stays the same. Only the market changes: five commodity sector ETFs in place of nine equity, bond, gold and FX instruments.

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
