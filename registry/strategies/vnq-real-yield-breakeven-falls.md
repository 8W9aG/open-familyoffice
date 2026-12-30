# REITs out only when the real yield rises and priced inflation falls

Draw `draw-1229094115`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** A rise in the real yield hurts REITs when the bond market lowers its price of inflation at the same time.
- **Rule:** Each day, hold VNQ, but hold bills while the smoothed 10-year TIPS yield is above, and the breakeven rate below, its level 126 days before.
- **Result:** Sharpe +0.46 against VNQ's +0.37 from 2004 to 2026, with a drawdown of 42% against 73%; rejected.

## What failed in `vnq-real-yield`

`vnq-real-yield` held `VNQ` each day when the 10-year TIPS yield (`DFII10`) was below its level 20 daily bars before, and bills otherwise. Its verdict is `rejected`, for two reasons:

- **It treated every rise in the yield as bad for REITs.** It left `VNQ` on about half of the days, and those days were no worse than the others.
- **It switched too often.** Costs took 125% of its Sharpe ratio before costs.

Two later trials fixed the costs, but not the first fault. Both are `rejected`:

- **`vnq-real-yield-shock-band`** left only after a rise of more than 0.5 points in 126 days. `VNQ` still beat bills in 8 of its 14 spells in bills.
- **`vnq-real-yield-unpaid-rise`** left when the yield rose and `VNQ` was in a downtrend. `VNQ` beat bills in 17 of its 20 spells. The price told the rule only that `VNQ` had already fallen. Its write-up asks for a measure of growth that does not read the price of `VNQ`.

An open draft, `vnq-real-yield-shock-claims` (PR #4840), tries jobless claims as that measure. It has no result yet. This trial tries another measure, from the bond market.

*2026-12-29 note:* PR #4840 merged after this unit's test. So this unit is trial 5 in the family, and the thesis was written without that result.

## The claim

A rise in the real yield hurts REITs when the bond market lowers its price of inflation at the same time. So hold `VNQ` by default, and move to bills only while both of these are true:

1. The real yield is higher than six months ago.
2. The 10-year breakeven inflation rate (`T10YIE`) is lower than six months ago.

This rule has a higher Sharpe ratio after costs and tax than `VNQ`, and a smaller drawdown.

## The mechanism

A nominal yield is the real yield plus the breakeven rate. So a rise in the real yield comes in one of two forms:

- **With a rising breakeven,** the market expects more demand and higher prices. Rents, occupancy and the cost to build a rival property rise too. They can pay for the higher discount rate.
- **With a falling breakeven,** money is tighter and nothing pays for it. The real cost of a REIT's debt rises, and the market expects its rents to grow more slowly. Both parts of the value, the rent and the capitalisation rate, move against the holder.

The effect can last. Appraisals follow past sales, leases reset over years, and a REIT refinances its debt over years. So the squeeze reaches earnings and dividends late. The traders who lose to the rule are those who hold REITs for the dividend while real money gets tighter.

**The main weakness.** The breakeven also holds a premium for the poor trading of TIPS. In a rush for cash, the TIPS yield rises and the breakeven falls, with no change in expected inflation. So in a crisis both conditions can come true for a reason that is not the thesis's. That can still be a good time to leave REITs, but it is not evidence for the mechanism.

## The sources

- **Main source:** Reid, B. (2018-04-25). *For Real Estate, All Rate Rises Are Not Created Equal.* MSCI (issue #4747), as `vnq-real-yield-unpaid-rise` read and quotes it. It says that the cause of a rise in rates matters more than the rise. Rises with strong growth help listed REITs, and rises into weak growth hurt them. These are model scenarios, not a backtest. The page gives no last day for its data, so the spec gives only the day of publication. It proposes no rule: the use of the breakeven is this thesis's own.
- **Pierzak (2025),** Nareit ([review](../../docs/literature/reits-rising-falling-rates.md)): REITs gained about as often while yields rose as while they fell. The review says that a test of growth must use a measure that markets price, or a series as first released. The breakeven is a market price.
- **D'Amico, Kim and Wei (2018)** ([review](../../docs/literature/tips-from-tips.md)): the evidence against a simple reading of the breakeven. In their model, the trading premium of TIPS carries 80% of the variance of 63-day changes in the breakeven, by the review's own count, and expected inflation 18%.
- **Banati, van Hofwegen, Wander and Tremblay (2015)** ([review](../../docs/literature/reit-interest-rate-risk.md)): the interest rate risk of REITs, as `vnq-real-yield` describes it.

This run was unattended and read no new outside source.

**What was known before the test.** The author had read the spells in bills of both later trials, and the reports on `VNQ`, `DFII10` and `T10YIE`. So the author knew that `VNQ` fell in 2008 and 2022, that the breakeven collapsed in late 2008, and that it peaked in April 2022. This idea carries that hindsight, and the deflated Sharpe ratio doesn't count it. The report on `T10YIE` also says that its direction failed as a gate on commodities, Treasuries and crypto in five units. No unit has read it together with the real yield, or on REITs.

## What the dependency graph says

The reports on `VNQ`, `DFII10` and `T10YIE` (`docs/tickers/`) each say that the latest graph records no usable edge for the series. So the thesis uses no edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10` and `T10YIE`, as known at each time (ALFRED's vintages).
- **Horizon:** daily, from the draw.
- **The real yield rises:** the mean of the last `smooth: 21` values of `DFII10` is above the same mean `lookback: 126` values before.
- **Priced inflation falls:** the mean of the last `smooth: 21` values of `T10YIE` is below the same mean `lookback: 126` values before.
- **Out:** hold bills while both are true. **In:** hold `VNQ` with the whole book on every other day.
- **Benchmark:** `VNQ` bought and held.

No number was tuned. Both windows, and the first condition, are those of `vnq-real-yield-unpaid-rise`. The only change from that trial is the second condition. There is one trial, with these values.

## The result expected, and what refutes it

Expected: `VNQ` is held on 70% to 85% of the days, with fewer than 40 spells in bills. The rule is out for most of the autumn of 2008 and the second half of 2022. It is slow, so it will miss the start of each fall.

Refuted if any of these is true:

- The Sharpe ratio after costs and tax is at or below that of `VNQ`.
- `VNQ` beats bills in half or more of the spells in bills. Then the breakeven does not tell a bad rise from a good one, which is the claim.
- The gain disappears without 2008 and 2009. Then it rests on the one episode in which the breakeven is known to mislead.

## The result

The test: `scripts/backtest.py vnq-real-yield-breakeven-falls`, on Yahoo Finance's daily bars of `VNQ` from 2004-10-01 to 2026-12-28 (5,595 periods). It read `DFII10` and `T10YIE` as known at each time. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Three checks failed:

- The deflated Sharpe ratio is 0.592 against the level 0.95, over 5 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.007 below that of `VNQ`. The one-sided p-value is 0.56, and the harness needs 0.10 or less.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +413.6% | +339.3% |
| A year | +7.6% | +6.9% |
| Volatility | 20.5% | 28.1% |
| Sharpe ratio | +0.42 | +0.37 |
| Max drawdown | −42.5% | −73.5% |

- **Time in REITs:** 75.2% of the days, inside the 70% to 85% expected.
- **Costs:** they take 8% of the Sharpe ratio before costs, against 125% for `vnq-real-yield`. So the rule fixed the cost of the first rule.
- **Chance:** the exposure null holds `VNQ` at random for the same share of time. The rule is at its 76th percentile (p = 0.24), so its choice of days is not distinguishable from a random one.
- **Factors:** the alpha against the five factors and momentum is 1.0% a year, with a standard error of 3.3%.

**After the source.** Before the publication of Reid (2018), on 2018-04-25, the rule's Sharpe ratio was +0.63 against `VNQ`'s +0.45. After it, over 2,180 periods, it was +0.34 against +0.44. The edge is absent after the source.

## The spells in bills

The returns are computed from the record's daily series after the test. Each one is the return of `VNQ` or of bills over the days that the rule was in bills.

| Spell | Days | VNQ | Bills |
| --- | ---: | ---: | ---: |
| 2004-10-01 to 2004-10-27 | 19 | +5.7% | +0.1% |
| 2005-06-27 to 2005-09-22 | 62 | +1.6% | +0.8% |
| 2005-10-27 to 2005-12-19 | 37 | +6.4% | +0.6% |
| 2005-12-22 | 1 | +0.6% | +0.0% |
| 2006-04-11 to 2006-04-13 | 3 | −1.6% | +0.0% |
| 2006-09-13 to 2006-10-25 | 31 | +5.0% | +0.6% |
| 2006-10-27 to 2006-10-30 | 2 | −0.1% | +0.1% |
| 2006-11-03 to 2006-11-06 | 2 | −0.2% | +0.1% |
| 2007-02-14 to 2007-03-15 | 21 | −6.8% | +0.4% |
| 2007-08-09 to 2007-10-30 | 58 | +3.4% | +0.9% |
| 2008-08-21 to 2009-04-02 | 155 | −54.7% | +0.3% |
| 2010-06-07 to 2010-06-28 | 16 | +5.3% | +0.0% |
| 2013-04-18 to 2013-12-23 | 174 | −8.4% | +0.0% |
| 2014-02-19 to 2014-03-10 | 14 | +0.3% | +0.0% |
| 2014-04-15 to 2014-05-13 | 20 | +4.3% | +0.0% |
| 2014-11-26 to 2015-02-04 | 47 | +10.2% | +0.0% |
| 2015-02-25 to 2015-03-25 | 21 | +1.2% | +0.0% |
| 2015-08-25 to 2016-02-25 | 127 | +6.0% | +0.1% |
| 2017-06-08 to 2017-06-16 | 7 | +2.0% | +0.0% |
| 2017-07-19 to 2017-09-08 | 37 | +1.6% | +0.2% |
| 2017-10-18 to 2017-11-16 | 22 | +0.7% | +0.1% |
| 2018-08-31 to 2018-09-24 | 16 | −3.1% | +0.1% |
| 2018-11-01 to 2019-02-28 | 80 | +8.3% | +0.8% |
| 2019-03-08 to 2019-03-12 | 3 | +2.0% | +0.0% |
| 2022-07-15 to 2022-08-12 | 21 | +12.7% | +0.2% |
| 2022-09-08 to 2023-04-12 | 149 | −9.9% | +2.6% |
| 2023-06-13 to 2023-07-17 | 23 | +4.5% | +0.5% |
| 2023-09-01 to 2023-09-22 | 15 | −6.0% | +0.3% |
| 2023-12-21 to 2024-03-15 | 58 | −1.8% | +1.3% |
| 2024-08-06 to 2024-08-21 | 12 | +4.3% | +0.2% |
| 2025-05-01 to 2025-06-05 | 25 | +1.3% | +0.4% |
| 2025-07-03 to 2025-07-08 | 3 | −0.9% | +0.1% |
| 2026-03-25 to 2026-04-22 | 20 | +7.5% | +0.3% |
| 2026-07-15 to 2026-09-03 | 37 | −0.9% | +0.5% |
| 2026-10-19 to 2026-10-21 | 3 | −0.3% | +0.1% |
| 2026-10-26 to 2026-12-28 | 44 | +6.6% | +0.8% |

`VNQ` beat bills in 23 of the 36 spells. The last spell is still open. One spell, from August 2008 to April 2009, gives more than the whole gain of the rule.

The next table leaves out whole calendar years. Its Sharpe ratios are over the bills, so they are lower than the record's. The last column is trial 2 on the same dates.

| Years | Strategy | VNQ | `vnq-real-yield-shock-band` |
| --- | ---: | ---: | ---: |
| All | 0.37 | 0.31 | 0.50 |
| Without 2022 | 0.46 | 0.38 | 0.52 |
| Without 2008 and 2009 | 0.28 | 0.42 | 0.49 |
| Without 2008, 2009 and 2022 | 0.39 | 0.53 | 0.52 |
| To 2014 | 0.66 | 0.38 | 0.67 |
| From 2015 | 0.06 | 0.24 | 0.30 |

## Did the thesis hold?

**No. All three refutations that the thesis stated came true:**

- After costs and tax, the Sharpe ratio is a little below that of `VNQ`.
- `VNQ` beat bills in most of the spells, not in fewer than half.
- Without 2008 and 2009, the rule is worse than `VNQ`.

**The breakeven did not tell a bad rise in the real yield from a good one.** The one spell that pays is the autumn of 2008. That is the episode in which, by D'Amico, Kim and Wei, the breakeven fell because TIPS traded poorly. So the rule left REITs in a rush for cash, and not because the market expected slower growth of rents.

**The case that fits the mechanism best is 2022, and there the rule failed.** The real yield rose from January, but the breakeven peaked only in April, and its six-month change turned down in July. So the rule held `VNQ` through the first half of the fall. It then left on 15 July and missed a rise of 12.7% in four weeks. Over the year it lost 26.5%, and `VNQ` lost 26.6%.

This does not refute Reid (2018). That page says that the cause of a rise in rates matters, and it proposes no rule. The test shows only that the direction of the breakeven is a poor sign of the cause.

**For the family:** three trials have now sorted rises in the real yield by their cause: with the price of `VNQ`, jobless claims and the breakeven. None has a higher Sharpe ratio than trial 2, which reads only the size of the rise. `vnq-real-yield-shock-claims` came close, at +0.56 against +0.58, and it keeps trial 2's limit on the size. This also agrees with the report on `T10YIE`: its direction has now failed as a gate in six units.

## What it did without

- **A clean measure of expected inflation.** The breakeven holds the trading premium of TIPS. The Federal Reserve posts a split of it, but rewrites that split's history (#4164), so a backtest on today's file would look ahead.
- **More episodes.** `DFII10` and `T10YIE` start in 2003 and `VNQ` in 2004, so the test holds one property crash.
- **The spread of VNQ.** The harness estimates it from daily ranges. The `wanted` entry asks for quoted spreads.

## The family

This trial raises the family's count to five. The four other members were run again as of their own records. All four stay `rejected`. Their deflated Sharpe ratios changed as follows:

| Member | Over 4 trials | Over 5 trials |
| --- | ---: | ---: |
| `vnq-real-yield` | 0.0025 | 0.0026 |
| `vnq-real-yield-shock-band` | 0.825 | 0.827 |
| `vnq-real-yield-unpaid-rise` | 0.332 | 0.333 |
| `vnq-real-yield-shock-claims` | 0.806 | 0.807 |

They rose a little, although the count went up. The deflated Sharpe ratio also reads the spread of the family's Sharpe ratios, and this trial lies inside that spread, which makes it narrower.

## Literature issues

None opened. Reid (2018) has an open issue, #4747, and the other sources have reviews in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.63% | +8.40% |
| Sharpe ratio, net | +0.418 | +0.457 |
| Maximum drawdown | -42.5% | -42.5% |
| Costs, of capital | 56.5% | 9.3% |
| Deflated Sharpe ratio | 0.592 | 0.885 |

The verdict does not change.
