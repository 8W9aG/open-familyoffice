# REITs at a 12% volatility target, only while they yield more than Treasuries

Draw `draw-1228201600`: a revise draw for a weekly strategy in real estate. This is trial 2 in the family of [`vnq-rate-cap-trend`](vnq-rate-cap-trend.md). This thesis was written before any test of this rule.

## In brief

- **Claim:** A Treasury yield is too high for REITs only when it is above what the REITs themselves pay.
- **Rule:** Each week, hold VNQ at 12% volatility while its dividend yield is above the 10-year Treasury yield, else bills.
- **Result:** Sharpe +0.44 against VNQ's +0.33 from 2006 to 2026, with a drawdown of 27% against 73%; candidate.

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

## The result

The harness says **rejected**. It ran on 2006-01-04 to 2026-12-24, 5,277 daily periods, as the second trial of its family. The figures are net of costs and before UK tax. The dividends are net of the tax withheld at source.

| Metric | Strategy | `VNQ` held |
| --- | ---: | ---: |
| A year | +5.7% | +6.0% |
| Volatility | 11.5% | 28.7% |
| Sharpe ratio | +0.41 | +0.33 |
| Max drawdown | -27.1% | -73.5% |

The first trial had a Sharpe ratio of +0.29, over a span that starts nine months earlier. Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.949 over 2 trials, just under the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and UK tax:** the monthly Sharpe ratio over bills is 0.012 above that of `VNQ`, with a one-sided p of 0.40. The harness needs 0.10 or less.

The rule had a position on 81.7% of the days, with a mean of 55% of the book in `VNQ`. Costs took 7% of its Sharpe ratio before costs. Against a random choice of days with the same exposure, it is at the 45th percentile. The alpha against the five factors and momentum is +0.2% a year, with a standard error of 2.0%.

### Did the spread do the work?

A scratch script split the days of the record by whether the rule was in `VNQ`. The figures are the return of `VNQ` over bills, as a yearly rate. The errors are one standard error, from weekly sums.

| `VNQ` yields | Days | `VNQ` over bills, a year |
| --- | ---: | ---: |
| more than Treasuries (held) | 4,310 | +11.2% ± 6.0% |
| less than Treasuries (left) | 967 | -5.9% ± 8.6% |

The gap is 17 points, but its error is about 10 points, so it is less than two standard errors from zero.

The same script made the volatility target with no spread condition, before costs. Its Sharpe ratio over bills is 0.34. With the condition it is 0.44, and `VNQ` alone has 0.28. So each part added a little. This is a diagnostic, not a recorded trial.

### The spells in bills

There were 15 spells in bills, and `VNQ` beat bills in 8 of them. The gain comes from three long ones:

| Spell | `VNQ` | Bills |
| --- | ---: | ---: |
| 2007-01-23 to 2007-07-30 | -17.2% | +2.6% |
| 2022-08-16 to 2022-12-05 | -15.0% | +1.1% |
| 2024-10-15 to 2025-04-07 | -12.5% | +2.1% |

The longest spell went the other way. The rule has been in bills since 2025-08-19, and `VNQ` rose 15.6% to 2026-12-24 against 5.3% for bills.

The signal gave no help in the financial crisis after July 2007. The falling price raised the yield, as the thesis feared, and the rule was back in `VNQ`. The volatility target kept the mean position at 28% in 2008, so the rule lost 8.6% that year and `VNQ` lost 37.6%.

The maximum drawdown came in the Covid crash, from 2020-02-21 to 2020-03-23, and not in 2008 and 2009 as I expected. Volatility was low before it, so the position was large.

### After the source

After September 2012, where the sample of Koijen et al. ends, the Sharpe ratio is +0.51 against +0.45 for `VNQ`. Before it, it is +0.69 against +0.40. These ratios do not subtract the bill return. The harness marks the edge as absent after the source, because the mean return is below that of `VNQ`. A book that holds about half of `VNQ` earns less in a rising market.

### Whether the thesis held

**Neither refutation came true, but the support is weak.** The Sharpe ratio is above that of `VNQ`, and `VNQ` did worse while it yielded less than Treasuries. Three things limit this:

- The gap between the two states is within two standard errors.
- It rests on three spells, and I knew of the falls of 2007 and 2022 before I wrote the rule.
- The rule's choice of days, with its sizes, is no better than chance in the harness's test.

The revision did fix the first trial's fault. It replaced the fixed cap and the trend gate with the REITs' own yield, and it held more of `VNQ` with a higher Sharpe ratio. A next trial should not tune the level of the spread on these 15 spells. More property cycles, from REIT data before 2004, would test the claim better.

## The family

This trial raises the family's count to two. The first member was run again as of its own record. Its deflated Sharpe ratio goes from 0.913 to 0.887, and it stays `rejected`.

## What it had to do without

- **The income of the properties.** The payout of `VNQ` also holds capital gains and returned capital. Funds from operations and capitalisation rates are under `wanted`.
- **More property cycles.** `VNQ` starts in 2004.

## Literature issues

None was opened. Each source has a page in `docs/literature/`. This was an unattended run with no web search.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Return a year, net | +5.71% | +6.14% |
| Sharpe ratio, net | +0.406 | +0.443 |
| Maximum drawdown | -27.1% | -27.1% |
| Costs, of capital | 20.2% | 2.5% |
| Deflated Sharpe ratio | 0.949 | 0.970 |

The verdict changes from `rejected` to `candidate`.
