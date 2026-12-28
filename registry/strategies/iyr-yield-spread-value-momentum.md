# US property shares, half on a wide dividend yield spread and half on their own momentum

Draw `draw-1228064000`: an explore draw for a monthly strategy in the real estate market. This thesis is committed before any test.

## In brief

- **Claim:** Property shares pay best when their dividend yield is wide against Treasuries or their own trend is up.
- **Rule:** Each month, hold half in `IYR` while its yield spread over the ten-year Treasury exceeds its five-year mean, and half while its 12-1 month return is positive, else bills.
- **Result:** Sharpe +0.30 against `IYR`'s +0.29 from 2006 to 2026, with a drawdown of 44% against 74%; rejected.

## The claim

Put half of the book in `IYR` while its dividend yield is high against the ten-year Treasury yield, compared with the last five years. Put the other half in `IYR` while its own return over 12 months, without the last month, is above zero. Each half that is off holds three-month Treasury bills. After costs, this rule earns a higher Sharpe ratio than `IYR` held, with a much smaller drawdown.

## The mechanism

- **Value.** A US REIT must pay out at least 90% of its taxable income, so its dividend follows its rents closely. For most companies, share buybacks make the dividend yield a poor measure of value. For a REIT the measure stays good. A buyer who wants income compares that yield with a Treasury yield. When the gap is wide against its own past, the price is low for the income that it buys, and the holder is paid more for the risk.
- **Momentum.** A low price can fall further. REITs borrow a lot, so a credit contraction makes a cheap REIT cheaper for a year or more. The price trend is negative in such a fall, so the momentum half is then in bills.
- **Both.** The two signals tend to disagree. Value buys after a fall, and momentum sells after one. So the sum should have a smoother return than either.

The ones who lose are the holders who sell property shares after a fall, when the yield is highest, and those who buy them for income when the yield is close to a Treasury yield.

**The reasons for doubt.**

- The yield uses the dividends of the past year. In a recession REITs cut them, so a high yield can be false. This was so in 2009.
- A Treasury yield is nominal, and rents rise with prices. So part of the gap is expected inflation, and not value.
- The value signal changes slowly. In 20 years it gives few independent bets.
- Each rule on REITs and interest rates in this repository was rejected, such as `vnq-real-yield` and `vnq-rate-cap-trend`. Those rules read the direction or the level of a yield. None compared the yield of the REITs with it.
- `hyg-baa-value-momentum` has the same form on high-yield bonds. It beat its benchmark's Sharpe ratio and was still rejected.

## The sources

- **Main source:** [Asness, Moskowitz and Pedersen (2013)](../../docs/literature/value-momentum-everywhere.md), "Value and Momentum Everywhere". Its data end in July 2011, and it was published in June 2013. It finds that value and momentum each pay in eight markets, that they are negatively correlated, and that the combination is better than either. It ranks assets against each other and doesn't time one asset, so this rule extends it. It has no test on REITs.
- [Boudoukh and others (2007)](../../docs/literature/payout-yield-asset-pricing.md): the dividend yield stopped predicting returns because companies moved to buybacks. That is why the test is on REITs. The page rests on the abstract and on secondary summaries.
- [Banati and others (2015)](../../docs/literature/reit-interest-rate-risk.md) and [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): the direction of yields does not time REITs, and their worst falls come in recessions. So the rule needs the momentum half.

The payout rule for REITs and the mechanism are my own statements, with no source page here.

**What was known before the test.** I knew that US property shares fell very far from 2007 to 2009, and fell again in 2020 and 2022. I also knew roughly that REIT yields were low against Treasury yields in 2007 and from 2022. So the backtest is not out of sample, and the deflated Sharpe ratio doesn't count that knowledge.

## What the dependency graph says

The latest build in `registry/graphs/all.json` names no edge for `IYR`, and `IYR` has no research report. The report on `VNQ`, a similar fund, says that no usable edge exists for it (`data_through: 2026-12-24`). The rule uses no edge, so the graph gives it no support.

## The exact rule

- **Ticker:** `IYR` (iShares U.S. Real Estate ETF), on daily bars from Yahoo Finance. It lists from June 2000, four years before `VNQ`. The draw suggested `SCHH`, `XLRE` and `REET`, but they list in 2011 or later, so a five-year mean would leave them no large property fall before 2020.
- **Series:** FRED's `DGS10`, the ten-year Treasury yield, as known at each bar.
- **Horizon:** monthly, from the draw.
- **Dividend yield:** the sum of the dividends over the last 252 bars, divided by the close. A day's dividend is the day's return with dividends less its price return, times the close of the day before.
- **Value half:** on when the dividend yield less the Treasury yield is above its own mean over 1,260 bars (about five years).
- **Momentum half:** on when the return with dividends reinvested, from 252 to 21 bars back, is above 0.
- **Sizing:** each half that is on puts 50% of the book in `IYR`. The rest is in three-month Treasury bills. There is no volatility target.
- **Benchmark:** `IYR` bought and held.

All windows come unchanged from `hyg-baa-value-momentum`, so nobody fitted them to REITs. No other value is tried.

## The result expected, and what refutes it

Expected: a mean exposure between 50% and 70%, a drawdown of 35% to 45% against 65% to 75% for `IYR`, and less than a fifth of the Sharpe ratio before costs lost to costs.

The thesis is refuted if one of these is true:

- The Sharpe ratio after costs is at or below that of `IYR` held.
- The deflated Sharpe ratio is below 0.95, or StepM does not reject zero alpha.
- After months with a wide yield spread, `IYR` earned no more over bills than after months with a narrow one. The value half then adds nothing.
- The two halves are on together more often than chance gives. Then they do not offset each other.

## The result

**Verdict: `rejected`.** Three checks that decide the verdict fail:

- The deflated Sharpe ratio is 0.911 over 1 trial, below the level of 0.95.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over bills is 0.012 below that of `IYR` held (one-sided p = 0.65).

The table is from the record, on 5,152 daily periods from 2006-07-05 to 2026-12-24. It is net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | The rule | `IYR` held |
| --- | ---: | ---: |
| Total | +148.8% | +167.6% |
| Return a year | +4.6% | +4.9% |
| Volatility | 16.1% | 28.1% |
| Sharpe ratio | +0.30 | +0.29 |
| Max drawdown | −44.3% | −74.5% |
| Mean exposure | 53% | 100% |

- **Costs:** they take 6% of the Sharpe ratio before costs.
- **Factors:** the alpha after the Fama–French five factors and momentum is −2.2% a year (standard error 2.5%).
- **Random dates:** the rule lands at the 63rd percentile of random holdings with the same exposure (p = 0.37).
- **Shared pool:** it doesn't qualify.
- **After the source:** after July 2011 the Sharpe ratio is +0.45, the same as that of `IYR`. The mean excess is −0.011% a period. So the source's date shows no edge on either side.

## Did the thesis hold?

**No. The second of its four refutations came true, and the first and the third escaped by less than their errors.**

| Refutation fixed in the thesis | What happened |
| --- | --- |
| The Sharpe ratio is at or below that of `IYR` | Not met, by 0.01. After tax, the harness's monthly comparison has the opposite sign |
| The deflated Sharpe ratio is below 0.95, or StepM does not reject zero alpha | **Met**, both parts |
| `IYR` earned no more after a wide yield spread | Not met, but the gap is +0.5 points a month with a standard error of 1.1 |
| The halves are on together more often than chance gives | Not met. They were on together in 20% of the months, and chance gives 25% |

The expectations about the holdings were right: the exposure, the drawdown and the costs are all in their stated ranges.

**The rule is a constant half position in `IYR`.** From the record's daily returns, I compared it with a fixed share of 53% in `IYR` and the rest in bills. That share is reset each day and pays no cost for it. These Sharpe ratios are over the bills with no adjustment for autocorrelation, so they are lower than the harness's.

| Span | The rule | Constant 53% | `IYR` held |
| --- | --- | --- | --- |
| All | +0.25, −44.3% | +0.25, −46.1% | +0.25, −74.5% |
| To the end of 2009 | +0.07, −44.3% | +0.05, −46.1% | +0.05, −74.5% |
| 2010 to 2019 | +0.66, −18.5% | +0.65, −12.4% | +0.65, −22.7% |
| From 2020 | 0.00, −39.7% | +0.15, −24.6% | +0.15, −42.3% |

Each cell gives the Sharpe ratio, then the maximum drawdown. In a circular block bootstrap with blocks of 21 days and 2,000 draws, the 95% interval of the gap in Sharpe ratio is −0.16 to +0.18 against either comparison. So the smaller drawdown comes from the smaller position, and not from the timing.

### What `IYR` earned after each state

A scratch script worked out both signals again from the cached prices and yields, for 245 months to November 2026. The figures are the return over bills in the month that followed, before costs and tax. The error is one standard error.

| Yield spread | Momentum | Months | Over bills, a month |
| --- | --- | ---: | --- |
| Wide | up | 48 | +1.2% ± 1.0% |
| Wide | down | 39 | +0.4% ± 2.1% |
| Narrow | up | 127 | +0.4% ± 0.4% |
| Narrow | down | 31 | +0.4% ± 1.1% |

- **Three of the four states paid the same.** The fourth, with both halves on, paid more, but less than one and a half standard errors above zero.
- **The value half bought volatility.** After a wide spread, the monthly standard deviation was 10.0%, against 5.0% after a narrow one. So the higher mean came with a lower Sharpe ratio.
- **There are few bets.** The wide spells number seven, and two of them lasted two months or less.

### Where the two halves helped and hurt

- **2007 to 2009.** Momentum left during 2007, and value came in at the start of December 2007. So the book held half of `IYR` through the whole of 2008 and lost 17.5%, against 40.4% for `IYR`. The two halves did offset each other, as the thesis said. But the sum was a half position in the worst year.
- **2020.** The momentum half was on when the crash started. Value came in on 2 March 2020, after the first fall and before the worst of it. The rule lost 31.4% from 14 February to 1 April, against 34.1% for `IYR`. Momentum then went off and the rule held about half for the rebound. It lost 12.8% in the year, against 5.7% for `IYR`.
- **2022 and 2023.** Both signals were off for much of the fall of 2022, and the rule lost 8.1% against 25.8%. It then sat in bills for nearly all of 2023, and earned 4.2% against 11.4%.

The value signal was off from February 2021 to the end of the test, because the Treasury yield rose against the fund's dividend yield. So from 2021 the rule is only the momentum half.

## What it had to do without

- **A longer history.** The five-year mean and `IYR`'s listing in 2000 leave a test from July 2006. It holds seven wide spells. REIT index yields from the 1970s are under `wanted`.
- **Forward dividends.** The yield uses the past year's payments, so it is too high after REITs start to cut them. This test did not measure that error.
- **A quoted spread for `IYR`.** The harness estimates the spread from daily ranges. The costs are small here, so a quote would not change the verdict.
- **An out-of-sample span.** I knew the broad history of REITs and of yields before I wrote the rule.

A new trial with another window would add little evidence, because the number of wide spells is so small. A test on REITs against each other, where each month gives many bets, is closer to the source.

## Literature

Each source has its page in `docs/literature/`, so this draw opens no literature issue. The run was unattended and read no new source.
