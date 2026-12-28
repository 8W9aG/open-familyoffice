# REITs, except while the Baa spread is wide and still widening

Draw `draw-1228041826`: a revise draw for a weekly strategy in the real estate market. It revises `vnq-credit-spread-regime-trend`, and it is trial 2 in that family. This thesis is committed before any test.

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
