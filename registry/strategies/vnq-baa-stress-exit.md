# REITs, except while the Baa spread is wide and still widening

Draw `draw-1228041826`: a revise draw for a weekly strategy in the real estate market. It revises `vnq-credit-spread-regime-trend`, and it is trial 2 in that family. This thesis is committed before any test.

## In brief

- **Claim:** REITs keep their premium and avoid credit crashes if you leave only while the Baa spread is wide and still widening.
- **Rule:** Each week, hold VNQ, except while the smoothed Baa spread is above its one-year mean and wider than a month ago, else bills.
- **Result:** Sharpe +0.26 against VNQ's +0.36 from 2004 to 2026, with a drawdown of 55% against 73%; rejected.

## What failed in `vnq-credit-spread-regime-trend`

The first rule held `VNQ` at a 12% volatility target while the ICE BofA high-yield spread was below 5.0 points and the 126-day return of `VNQ` was positive. Its verdict is `rejected`. Three things failed:

- **It had three years of data and no recession.** FRED serves only the last three years of `BAMLH0A0HYM2`. So the test ran from December 2023, and it never met the event that the thesis is about.
- **It traded too much.** Costs took 254% of its Sharpe ratio before costs. The volatility target and the 126-day trend changed the position often. The credit spread did not cause those trades.
- **It left REITs for reasons that the thesis did not give.** Its mean exposure was 53%, while the credit gate had little to act on. The price trend and the volatility target took it out of a market that rose.

## The claim

Hold `VNQ` by default. Move to bills only while the Baa corporate bond spread is both above its one-year mean and wider than a month ago. This rule keeps most of the premium of REITs and avoids a large part of the falls that come with a credit contraction. So its Sharpe ratio after costs and tax is above that of `VNQ`, and its drawdown is smaller.

## The mechanism

REITs pay out most of their income, so they must borrow or sell shares to grow and to repay debt. When credit tightens, the cost of that debt rises, and lenders to property ask for more security. Tenants also fail more often. Pierzak (2025) finds that the severe losses of REITs came in quarters of weak growth, and not in quarters of rising yields. The corporate bond spread is a market price of the same risk, and it comes with no publication lag of a quarter.

The spread must be wide **and** widening. A small widening in a calm market is noise. A wide spread that narrows marks the start of a recovery, when the assets that fell most often rise first. A rule that waits for a calm level misses that rise.

The effect lasts for weeks if property lenders and REIT holders react slowly to the bond market. The ones who lose are the holders who must sell after the credit contraction is clear, and those who keep REITs for the dividend through it.

The case against the thesis is simple. Shares of REITs trade each second, and they may already hold all that the spread knows. Then the rule sells after the fall and gives up the premium.

## The sources

- **Main source: Pierzak (2025),** [the literature page](../../docs/literature/reits-rising-falling-rates.md). Its data end in the fourth quarter of 2024, and it was published on 2025-02-21. It is a trade association's post. Its growth split uses the same period's GDP, so it is a description and not a forecast.
- **`crypto-baa-turn`:** the form of the rule and all three windows come from this unit. It is itself rejected. It gives a rule that nobody fitted to REITs.
- **`docs/tickers/VNQ.md`** (`data_through: 2026-12-24`), section 8, proposes a credit filter on `VNQ`. The report read the whole history, so the idea carries hindsight.

This run was unattended and read no new source.

**What was known before the test.** The author knew that REITs fell in 2008, 2020 and 2022, and that credit spreads widened in each. The author also knew that `vnq-real-yield-shock-band` had a Sharpe ratio of +0.58 and was rejected. The deflated Sharpe ratio counts two trials, and it doesn't count that knowledge.

## What the dependency graph says

The report on `VNQ` says that the latest build records no usable edge for it. So the thesis uses no edge, and the graph gives it no support. `BAA10Y` is also on the project's list of stale prices (`open_familyoffice/research/stale_prices.py`), so its daily changes can follow other markets late. The rule reads a 20-day mean once a week, so it does not rest on daily timing.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `BAA10Y`, Moody's Baa corporate bond yield less the 10-year Treasury yield, as known at each time.
- **Horizon:** weekly, from the draw. The rule acts at the start of each ISO week.
- **Signal:** `s` is the 20-value mean of the spread (`smooth: 20`).
- **In:** hold `VNQ` with the whole book while `s` is at or below the 250-value mean of the spread (`year: 250`), or at or below its own value 20 values before (`month: 20`).
- **Out:** hold three-month Treasury bills in every other week.
- **Sizing:** no volatility target and no price trend, because those caused the costs of the first rule.
- **Benchmark:** `VNQ` bought and held.
- **Family:** `vnq-credit-spread-regime-trend`. No other value was tried.

## The result expected, and what refutes it

Expected: `VNQ` is held in 65% to 85% of the weeks. Costs take less than a tenth of the Sharpe ratio before costs. The rule is in bills for most of the fall from September 2008, and its drawdown is well below that of `VNQ`.

Refuted if the Sharpe ratio after costs is at or below that of `VNQ`, or if the drawdown is not smaller. A gain that comes only from 2008 and 2009 is weak evidence, so the write-up also reports the result without those years.

## The result

The test: `scripts/backtest.py vnq-baa-stress-exit --family`, on Yahoo Finance's daily bars of `VNQ` from 2004-10-05 to 2026-12-24 (5,592 periods). It read `BAA10Y` as known at each time. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Four checks that decide the verdict failed:

- The deflated Sharpe ratio is 0.305 against the level 0.95, over 2 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.065 below that of `VNQ` (one-sided p = 0.89).
- The maximum drawdown is 57.2%, over the cap of 50%.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +112.9% | +329.2% |
| A year | +3.5% | +6.8% |
| Volatility | 19.5% | 28.1% |
| Sharpe ratio | +0.20 | +0.36 |
| Max drawdown | −57.2% | −73.5% |

- **Time in REITs:** 73.3% of the days, inside the 65% to 85% expected.
- **Costs:** they take 18% of the Sharpe ratio before costs, against 254% for the first rule. That is within Carver's limit of a third, but above the tenth that the thesis expected.
- **Chance:** the exposure null holds `VNQ` at random for the same share of time. The rule is at its 9.7th percentile (p = 0.90). So it chose its days worse than most random choices.
- **Factors:** the alpha against the five factors and momentum is −2.0% a year, with a standard error of 3.3%.
- **After the source:** in the 497 periods after 2024, the Sharpe ratio is +0.70 against +0.65 for `VNQ`. But the mean excess is −0.007% a period, and two years are too few to show an edge.

The family's first rule was rerun with this one. It stays rejected, and its deflated Sharpe ratio is now 0.072, because the family has two trials.

## The spells in bills

The rule had 33 spells in bills. `VNQ` earned less than bills in only 10 of them. These are the spells in which `VNQ` moved by more than 8%:

| Spell | Days | VNQ | Bills |
| --- | ---: | ---: | ---: |
| 2007-08-07 to 2007-10-15 | 49 | +10.6% | +0.8% |
| 2008-07-22 to 2009-01-20 | 126 | −49.5% | +0.4% |
| 2009-03-24 to 2009-05-04 | 29 | +26.4% | +0.0% |
| 2011-12-13 to 2012-01-30 | 32 | +12.0% | +0.0% |
| 2014-10-28 to 2015-03-02 | 85 | +9.3% | +0.0% |
| 2018-11-06 to 2019-02-19 | 70 | +8.5% | +0.7% |
| 2020-03-17 to 2020-05-04 | 34 | +11.9% | +0.0% |
| 2022-10-25 to 2022-11-28 | 24 | +8.4% | +0.4% |
| 2024-08-13 to 2024-09-23 | 29 | +9.2% | +0.6% |

The rule avoided one large fall, in 2008. In 2020 it left on 17 March, after most of the crash, and missed part of the rebound. In 2022 it was out for four short spells, and `VNQ` rose in three of them.

The next table leaves out whole calendar years. Its Sharpe ratios are over the bills, so they are lower than the record's. They were computed from the record's series after the test.

| Years | Strategy | VNQ |
| --- | ---: | ---: |
| All | 0.18 | 0.31 |
| Without 2008 and 2009 | 0.17 | 0.42 |
| Without 2020 | 0.22 | 0.33 |
| Without 2022 | 0.31 | 0.37 |
| To 2014 | 0.34 | 0.37 |
| From 2015 | −0.01 | 0.24 |

## Did the thesis hold?

**No.** The Sharpe ratio after costs is below that of `VNQ`, which is the first refutation that the thesis stated. The drawdown is smaller, but it is still over the harness's cap.

The revision fixed the faults of the first rule: it has 22 years of data, two crises and lower costs. The faults hid a weak signal. Two things explain it:

- **REITs move first.** The rule reads a 20-day mean once a week, so it sees a contraction weeks after `VNQ` has fallen. That is the case against the thesis, and the data agree with it.
- **Most widenings pass.** Outside 2008, `VNQ` usually rose while the spread was wide and widening. The rule gave up that return each time.

The rule had to do without a long high-yield spread. The spec's `wanted` entry names it. A faster series could leave earlier, but this result gives no evidence that it would.

No new literature issue was opened. Pierzak (2025) has a page, and this thesis cites no other paper.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.46% | +4.51% |
| Sharpe ratio, net | +0.201 | +0.259 |
| Maximum drawdown | -57.2% | -54.8% |
| Costs, of capital | 40.7% | 5.0% |
| Deflated Sharpe ratio | 0.305 | 0.497 |

The verdict does not change.
