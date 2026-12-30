# REITs out only when the real yield rises and REITs fall behind

Draw `draw-1228111902`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, and it is trial 3 in that family. This thesis was written before any test.

## In brief

- **Claim:** A rise in the real yield hurts REITs only when growth does not pay for it, and a downtrend in REITs shows when that is so.
- **Rule:** Each day, hold VNQ, but hold bills while the smoothed 10-year TIPS yield is above its level 126 days before and VNQ is in a downtrend.
- **Result:** Sharpe +0.31 against VNQ's +0.33 from 2005 to 2026, with a drawdown of 48% against 73%; rejected.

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

## The result

The test: `scripts/backtest.py vnq-real-yield-unpaid-rise`, on Yahoo Finance's daily bars of `VNQ` from 2005-07-18 to 2026-12-24 (5,395 periods). It read `DFII10` as known at each time. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Three checks failed:

- The deflated Sharpe ratio is 0.409 against the level 0.95, over 3 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.036 below that of `VNQ`. The one-sided p-value is 0.79, and the harness needs 0.10 or less.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +176.3% | +250.5% |
| A year | +4.9% | +6.0% |
| Volatility | 21.3% | 28.5% |
| Sharpe ratio | +0.28 | +0.33 |
| Max drawdown | −49.4% | −73.5% |

- **Time in REITs:** 80.6% of the days, inside the 75% to 90% expected.
- **Costs:** they take 9% of the Sharpe ratio before costs, against 125% for `vnq-real-yield`. So the rule fixed the cost of the first rule.
- **Chance:** the exposure null holds `VNQ` at random for the same share of time. The rule is at its 22nd percentile, so its choice of days was worse than most random choices.
- **Factors:** the alpha against the five factors and momentum is −1.6% a year, with a standard error of 3.4%.

**After the source.** Before the publication of Reid (2018), on 2018-04-25, the rule's Sharpe ratio was +0.50 against `VNQ`'s +0.40. After it, over 2,179 periods, it was +0.16 against +0.44. The edge is absent after the source.

## The spells in bills

The returns are computed from the record's daily series after the test. Each one is the return of `VNQ` or of bills over the days that the rule was in bills.

| Spell | Days | VNQ | Bills |
| --- | ---: | ---: | ---: |
| 2007-06-14 to 2007-10-30 | 97 | −3.2% | +1.7% |
| 2008-08-01 to 2008-09-03 | 23 | +4.7% | +0.2% |
| 2008-09-19 | 1 | +3.0% | +0.0% |
| 2008-10-06 to 2009-04-02 | 124 | −49.3% | +0.1% |
| 2013-08-23 to 2013-11-05 | 52 | +5.9% | +0.0% |
| 2013-11-19 to 2014-02-14 | 60 | +4.8% | +0.0% |
| 2015-07-16 to 2015-10-29 | 75 | +4.0% | +0.0% |
| 2016-02-09 to 2016-02-25 | 12 | +5.5% | +0.0% |
| 2016-11-23 to 2017-01-26 | 43 | +5.7% | +0.1% |
| 2017-02-08 to 2017-02-22 | 10 | +2.7% | +0.0% |
| 2017-03-23 to 2017-04-19 | 19 | +5.0% | +0.1% |
| 2018-02-06 to 2018-06-18 | 92 | +7.3% | +0.6% |
| 2019-01-07 to 2019-02-01 | 19 | +11.5% | +0.2% |
| 2022-02-18 to 2022-04-05 | 32 | +7.1% | +0.1% |
| 2022-05-12 to 2023-02-07 | 186 | −0.0% | +2.4% |
| 2023-03-13 to 2023-04-12 | 22 | +3.2% | +0.4% |
| 2023-06-13 to 2023-07-05 | 15 | +3.2% | +0.3% |
| 2023-08-28 to 2023-12-08 | 73 | +4.2% | +1.6% |
| 2025-04-07 to 2025-07-08 | 63 | +6.7% | +1.1% |
| 2026-10-05 to 2026-11-11 | 28 | +8.4% | +0.5% |

`VNQ` beat bills in 17 of the 20 spells. Most of the reduction in the drawdown comes from one spell, from October 2008 to April 2009.

The next table leaves out whole calendar years. Its Sharpe ratios are over the bills, so they are lower than the record's.

| Years | Strategy | VNQ |
| --- | ---: | ---: |
| All | 0.24 | 0.28 |
| Without 2022 | 0.32 | 0.35 |
| Without 2008 and 2009 | 0.18 | 0.38 |
| Without 2008, 2009 and 2022 | 0.27 | 0.49 |

Over the same dates, `vnq-real-yield-shock-band` had a Sharpe ratio over the bills of 0.47. So the second condition made the family's best rule worse.

## Did the thesis hold?

**No. Both refutations that the thesis stated came true.** The Sharpe ratio is below that of `VNQ`, and `VNQ` beat bills in most of the spells, not in fewer than half.

The price did not tell a bad rise in the yield from a good one. It told the rule that `VNQ` had already fallen. The two slow averages and the six-month change in the yield confirm a fall late, and `VNQ` often rose after that. In 2022 the rule was in `VNQ` until 18 February, went back on 6 April, and left again on 12 May. In the 186 days that followed, `VNQ` was flat. `vnq-real-yield-shock-band` was in bills from 8 April that year, and `VNQ` fell 25.8% in its spell.

This does not refute Reid (2018). That page says that the cause of a rise in rates matters, and it proposes no rule. The test shows only that a downtrend in `VNQ` is a poor sign of the cause.

A next trial in this family should not add a price trend. A measure of growth that does not read the price of `VNQ` would be a different test.

## What it did without

- **A direct measure of growth.** The rule reads growth from the price of `VNQ`, and that is the part that failed.
- **More episodes.** `DFII10` starts in 2003 and `VNQ` in 2004, so the test holds one property crash.
- **The spread of VNQ.** The harness estimates it from daily ranges. The `wanted` entry asks for quoted spreads.

## The family

This trial raises the family's count to three. Both earlier members were run again as of their own records. The deflated Sharpe ratio of `vnq-real-yield` goes from 0.010 to 0.005, and that of `vnq-real-yield-shock-band` from 0.918 to 0.877. Both stay `rejected`.

*2026-12-29 note:* Trial 4 (`vnq-real-yield-shock-claims`) raised the family count to four. Rerun through 2026-12-28, this unit's deflated Sharpe ratio updated from 0.409 to 0.332; its verdict stays `rejected`.

## Literature issues

- Reid (2018), MSCI: issue #4747.
- Moss, Clare, Thomas and Seaton (2015): issue #4748. It needs the PDF from the maintainer.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.85% | +5.48% |
| Sharpe ratio, net | +0.278 | +0.310 |
| Maximum drawdown | -49.4% | -48.1% |
| Costs, of capital | 28.5% | 3.3% |
| Deflated Sharpe ratio | 0.333 | 0.697 |

The verdict does not change.
