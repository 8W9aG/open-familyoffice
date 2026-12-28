# REITs at a 12% volatility target, only while they yield more than Treasuries

Draw `draw-1228201600`: a revise draw for a weekly strategy in real estate. This is trial 2 in the family of [`vnq-rate-cap-trend`](vnq-rate-cap-trend.md). This thesis was written before any test of this rule.

## What failed in `vnq-rate-cap-trend`

The first rule held `VNQ` at 12% volatility only while the 10-year Treasury yield was below 4.5% and the 126-day return of `VNQ` was positive. It was rejected: its Sharpe ratio was +0.29 against +0.36 for `VNQ` held. It had two faults:

- **The cap was a fixed number.** A 4.5% yield is high next to a REIT that pays 3%, and low next to one that pays 8%. The cap read only the Treasury's side of that comparison.
- **The trend gate left late and came back late.** The mean position was 41% of the book. Other rules on `VNQ` with a trend gate were rejected too, such as `vnq-vol-managed-long-trend` and `vnq-real-yield-unpaid-rise`.

## The claim

A Treasury yield is too high for REITs only when it is above what the REITs themselves pay. So hold `VNQ` at 12% volatility while its dividend yield is above the 10-year Treasury yield, and hold bills otherwise. This rule has a higher Sharpe ratio after costs than `VNQ` held.

## The mechanism

- **Carry.** The yield of `VNQ` less the Treasury yield is what a holder earns over a safe bond if no price changes. When it is negative, the holder needs the rents to grow to earn as much as the bond pays.
- **Who loses.** Investors who buy REITs for income compare the payout with that of a bond. While REITs pay more, they buy. When bonds pay more, they leave slowly, because they look at yields a few times a year. The buyer who pays for growth at a negative spread loses to the rule.
- **The size.** A high dividend yield can also mean that the price has just collapsed. The volatility target of the first rule stays, so the position is small in such a time.

**The reasons for doubt.**

- **The signal buys a fall.** When the price falls and Treasury yields fall too, as in a recession, the spread widens. The rule is then in REITs, and only the volatility target limits the loss.
- **A nominal yield is compared with a real asset.** Rents grow with inflation, and a Treasury coupon does not. So a spread of zero is a high bar while inflation is high.
- **Growth can matter more than yields.** Pierzak (2025) finds that REITs rose as often while yields rose as while they fell.
- **Few episodes.** The spread moves slowly, so the test holds only a few changes of sign.

## The sources

- [Koijen, Moskowitz, Pedersen and Vrugt (2018)](../../docs/literature/carry.md), "Carry", is the main source. An asset's carry is its expected return if its price does not change, and it predicts returns in several asset classes. The sample of the working paper that the repository reviewed ends in September 2012, and the journal version was published in 2018. The paper compares assets within a class, before costs. It does not test REITs, or a REIT against a Treasury. That step is my own.
- [Banati, van Hofwegen, Wander and Tremblay (2015)](../../docs/literature/reit-interest-rate-risk.md): equity REITs have a positive bond beta in the same month. The report does not show that yields forecast REITs.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md) is the evidence against, as above.
- [Harvey et al. (2018)](../../docs/literature/impact-of-volatility-targeting.md): a constant volatility raised the Sharpe ratio of US equities and cut the left tail.

**What I knew before the test.** I had read the results of the other rules on `VNQ`, and I know that REITs fell in 2007 to 2009 and in 2022. I also printed the payouts of `VNQ` with its close on each ex-date, to check that no payout is missing: each full year has four. That list shows roughly when the yield was low, so the idea carries hindsight. I did not compute any return of the rule.

## What the dependency graph says

The report on `VNQ` (`docs/tickers/VNQ.md`, `data_through: 2026-12-24`) says that the latest graph has no usable edge for it. The only edge from `DGS10` in the build as of 2020-01-01 is to crude oil. So the rule uses no edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, on Yahoo Finance's daily bars. **Series:** FRED's `DGS10`, as known at each time. **Horizon:** weekly.
- **The payout of a year:** the growth over 252 bars of the total-return level over the price. This is close to the sum of each payout over the price before it.
- **Its median over 63 bars.** Ex-dates move by some days from year to year, so a window of 252 bars sometimes holds three or five payouts, and not four. The median removes such a jump.
- **The yield on today's price:** that median, times the 252-bar mean price, over the last price.
- **Condition:** hold `VNQ` while this yield, in percent, is above `DGS10`. Else hold bills.
- **Sizing:** scale the position down to 12% annual volatility over the last 63 bars, as the first rule does, and never up. The rest is in bills.
- **Benchmark:** `VNQ` bought and held.

The level for the spread is zero, because that is where the two pay the same. The volatility target and its window are those of the first rule. The other windows are one year and one quarter. No other value is tried.

## The result expected, and what refutes it

Expected: `VNQ` held in 60% to 80% of the weeks, a Sharpe ratio near +0.4, and a drawdown of 25% to 40%, most of it in 2008 and 2009. The deflated Sharpe ratio will probably stay below 0.95.

The thesis is refuted if one of these is true:

- The Sharpe ratio, net of costs, is at or below that of `VNQ` held.
- `VNQ` earned as much or more over bills in the weeks when it yielded less than Treasuries as in the weeks when it yielded more. Then the volatility target did the work, and not the spread.
