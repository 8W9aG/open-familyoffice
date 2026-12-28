# REITs out only when the real yield rises and REITs fall behind

Draw `draw-1228111902`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, and it is trial 3 in that family. This thesis was written before any test.

## What failed in `vnq-real-yield`

`vnq-real-yield` held `VNQ` each day when the 10-year TIPS yield (`DFII10`) was below its level 20 daily bars before, and bills otherwise. Its verdict is `rejected`, for two reasons:

- **It treated every rise in the yield as bad for REITs.** It left `VNQ` on about half of the days, and those days were no worse than the others.
- **It switched too often.** Costs took 125% of its Sharpe ratio before costs.

The first revision, `vnq-real-yield-shock-band`, left only after a rise of more than 0.5 points in 126 days. That fixed the costs, but not the first fault. `VNQ` beat bills in 8 of its 14 spells in bills. It is also `rejected`. A larger rise is still not always a bad one, so the size of the rise is not the right test.

## The claim

A rise in the real yield hurts REITs only when growth does not pay for it. The price of REITs shows which kind of rise it is. So hold `VNQ` by default, and move to bills only while both of these are true:

1. The real yield is higher than six months ago.
2. `VNQ` is in a downtrend.

This rule has a higher Sharpe ratio after costs and tax than `VNQ`, and a smaller drawdown.

## The mechanism

The value of a property is its rent divided by a capitalisation rate. A higher real yield raises that rate and the cost of a REIT's debt. When the yield rises because the economy is stronger, rents and occupancy rise too, and they can outweigh the higher rate. When the yield rises without growth, nothing offsets it.

The yield alone can't tell the two apart. The price can, because it holds the market's view of both the rents and the rate. A rising yield with a rising `VNQ` says that growth pays for the yield. A rising yield with a falling `VNQ` says that it does not.

The fall can then go on for some time. Appraisals follow past sales, and a REIT refinances its debt over years, so the higher yield reaches earnings and dividends late. The traders who lose to the rule are those who hold REITs for the dividend while the cost of debt goes up.

Each condition alone has a known fault. The yield alone leaves in growth. The trend alone also leaves in short falls that have nothing to do with rates, and it buys back late.

## The sources

- **Main source:** Reid, B. (2018-04-25). *For Real Estate, All Rate Rises Are Not Created Equal.* MSCI. <https://www.msci.com/research-and-insights/blog-post/for-real-estate-all-rate-rises-are-not-created-equal>. Read through a web-fetch subagent. It says that "it's the macroeconomic fundamentals driving interest rates, not the rise itself, that are most important". In its scenario of strong growth, listed REITs rise with yields. In its scenario of rate rises into weak growth, they fall. These are model scenarios, not a backtest, and the page gives no last day for its data. So the spec gives only the day of publication, and the backtest is split there. The page proposes no trading rule: the use of the price trend is this thesis's own.
- **Pierzak (2025),** Nareit ([review](../../docs/literature/reits-rising-falling-rates.md)): REITs gained about as often while yields rose as while they fell. This is why the rule does not leave on the yield alone.
- **Banati, van Hofwegen, Wander and Tremblay (2015)** ([review](../../docs/literature/reit-interest-rate-risk.md)): the interest rate risk of REITs, as `vnq-real-yield` describes it.
- **Not read:** Moss, Clare, Thomas and Seaton (2015), *Trend Following and Momentum Strategies for Global REITs*. It is about the trend half of this rule, but its host refused the fetch. Nothing here rests on it.

**What was known before the test.** The author had read the table of the 14 spells of `vnq-real-yield-shock-band`, and knew that REITs fell in 2008 and 2022 while the real yield rose. The idea of a second condition comes from that table, so it carries hindsight. The deflated Sharpe ratio counts three trials, and it doesn't count that knowledge. The author also knew that several trend rules on `VNQ` were rejected, such as `vnq-rate-cap-trend`.

## What the dependency graph says

The report on `VNQ` (`docs/tickers/VNQ.md`, `data_through: 2026-12-24`) says that the latest graph records no usable edge for it. The report on `DFII10` says the same for the yield. So the thesis uses no edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars, with dividends reinvested in the trend. `VNQ` pays much of its return as dividends, so a price without them understates its trend.
- **Series:** FRED's `DFII10`, as known at each time (ALFRED's vintages).
- **Horizon:** daily, from the draw.
- **The yield rises:** the mean of its last `smooth: 21` values is above the same mean `lookback: 126` values before.
- **`VNQ` is in a downtrend:** the mean of its last `smooth: 21` levels is below the mean of its last `trend: 200` levels.
- **Out:** hold bills while both are true. **In:** hold `VNQ` with the whole book on every other day.
- **Benchmark:** `VNQ` bought and held.

No number was tuned. The 126 values are those of `vnq-real-yield-shock-band`. The 200 days are the usual long moving average. The 21 days are one month, and they are there to cut the switches that sank `vnq-real-yield`. There is one trial, with these values.

## The result expected, and what refutes it

Expected: `VNQ` is held on 75% to 90% of the days, with fewer than 40 spells in bills. `VNQ` earns less than bills in more than half of those spells. The Sharpe ratio is above that of `VNQ`, and the drawdown is smaller. The rule is slow, so it will miss the start of each fall.

Refuted if either of these is true:

- The Sharpe ratio after costs and tax is at or below that of `VNQ`.
- `VNQ` beats bills in half or more of the spells in bills. Then the price does not tell a bad rise from a good one, which is the claim.
