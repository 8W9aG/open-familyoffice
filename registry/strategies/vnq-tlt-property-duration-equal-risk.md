# VNQ and TLT held together at equal risk

Draw `draw-1228064403`: a revise draw for a monthly real estate strategy. It revises [`vnq-tlt-property-duration-barbell`](vnq-tlt-property-duration-barbell.md). This thesis was written before any test.

## In brief

- **Claim:** `VNQ` and `TLT` held together at equal risk earn a higher net Sharpe ratio than the two funds in equal shares.
- **Rule:** Each month, weight `VNQ` and `TLT` by the inverse of their volatility over 252 days, always invested.
- **Result:** Sharpe +0.31 against `1/N`'s +0.39 from 2003 to 2026, with a drawdown of 38.1% against 37.5%; rejected.

## The claim

`VNQ` and `TLT` held together at all times, each weighted by the inverse of its volatility, earn a higher net Sharpe ratio than the two funds in equal shares, with a smaller drawdown.

## What failed in the parent, and what this changes

The parent held only the stronger fund by 126-day return, and only while its 200-day return was above zero. Its record shows two failures:

- **It chose badly.** On the days that it held a fund, it earned less than the pair did. Its days in the market did better than only 5% of random days with the same exposure (`exposure null percentile` 0.052).
- **It gave up the offset.** It never held both funds, so a rise in one could not pay for a fall in the other. Its Sharpe ratio was +0.11 against +0.32 for `1/N`.

So this revision removes the choice, the trend gate and the volatility target. It keeps the two funds and the monthly horizon. The only decision left is how much of each fund to hold.

## The mechanism

- **Balance of risk.** `VNQ` is about twice as volatile as `TLT` (28% against 14% a year, from their reports). In equal shares, `VNQ` sets most of the pair's risk. At equal risk, each fund can offset the other.
- **Two causes of loss.** Pierzak (2025) finds that the worst REIT losses come in recessions with falling yields. Long Treasuries usually gain then.
- **Leverage aversion.** Asness, Frazzini and Pedersen (2012) argue that investors who can't borrow pay too much for the riskier asset. They lose to a holder who balances risk.

The offset can fail. Banati et al. (2015) find a positive bond beta in REITs once equity factors are held fixed. So when yields rise quickly, both funds can fall together, as in 2022. This rule has no defence against that, and more `TLT` than equal shares makes it worse.

## The sources

- **Asness, Frazzini and Pedersen (2012)**, "Leverage Aversion and Risk Parity", reviewed in [`docs/literature/leverage-aversion-risk-parity.md`](../../docs/literature/leverage-aversion-risk-parity.md). This is the main source. Its data ends in June 2010, and it was published in January/February 2012. The paper balances stocks and bonds from three years of monthly returns, and adds leverage. This unit uses one year of daily returns and no leverage, so it tests the paper's idea and not its portfolio.
- **Maillard, Roncalli and Teïletche (2010)**, reviewed in [`docs/literature/equal-risk-contribution.md`](../../docs/literature/equal-risk-contribution.md). With two assets, inverse volatility gives equal risk contributions whatever the correlation is. Their backtests use one year of daily returns and a monthly rebalance, as this rule does.
- **Banati, van Hofwegen, Wander and Tremblay (2015)**, reviewed in [`docs/literature/reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md), and **Pierzak (2025)**, reviewed in [`docs/literature/reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md).

## What the dependency graph says

The reports on [`VNQ`](../../docs/tickers/VNQ.md) and [`TLT`](../../docs/tickers/TLT.md) (section 4 of each) find no usable edge into either fund. This rule forecasts nothing, so it uses no edge.

## The exact rule

- **Each month:** weight each fund by 1 over the standard deviation of its last 252 daily returns. The shares sum to 1.
- **No other signal:** the book is always invested. Until `VNQ` has a year of bars, in late 2005, it holds `TLT` alone. That part of the record tests nothing about the claim.
- **Benchmark:** the harness's default, which is the two funds bought and held, and `1/N` of them.
- **Parameter, fixed before the test:** `window: 252`, from Maillard et al. No other value was tried.

**What I knew before the test.** I had read both funds' reports and the parent's record. So I knew that `VNQ` lost 73% to 2009, that `TLT` lost 31% in 2022 and that `1/N` scored +0.32. I also knew that `tlt-hyg-risk-parity-hourly`, the same idea on two bond funds, beat its benchmark but was rejected. I chose the change because the parent's choice of fund failed, and that is hindsight. So this is a second trial in the family.

## The result expected, and what refutes it

**Expected:** a net Sharpe ratio 0.02 to 0.10 above that of `1/N`, a drawdown under 35%, and little cost. The gain should come mostly before 2020. A pass is unlikely: a gap that small is hard to tell from luck in 20 years of returns.

**Refuted** if the net Sharpe ratio is not above that of `1/N`, or if the drawdown is not smaller.

## The result

The harness ran the rule from 2003-08-04 to 2026-12-24, on 5,887 days (`backtests/vnq-tlt-property-duration-equal-risk.json`). The verdict is **rejected**, and the thesis is **refuted** on both of its conditions. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Measure | This rule | `1/N` | Bought and held |
| --- | ---: | ---: | ---: |
| Return a year | +4.80% | +5.70% | +5.86% |
| Sharpe ratio | +0.306 | +0.362 | +0.377 |
| Maximum drawdown | 38.1% | 37.8% | 37.8% |

- **Checks:** the deflated Sharpe ratio is 0.888 against the level of 0.95, over the family's two trials. StepM does not reject an alpha of zero. After costs and UK tax, the monthly Sharpe ratio is 0.022 below the benchmark's.
- **Factors:** the alpha on the five Fama–French factors and momentum is +1.59% ± 2.39% a year.
- **After the source:** the edge did not hold. Up to June 2010 the rule scored +0.65 against +0.59. After it, the rule scored +0.39 against +0.47.

## What it shows

- **It repaired the parent, but only up to the pair.** The parent scored +0.11, on a sample that starts two months earlier. Most of the difference comes from holding both funds all the time, which `1/N` does with no rule.
- **Equal risk helped in the crash and hurt after 2020.** From October 2005 to the end of 2019, the rule scored +0.60 against +0.48 for the pair bought and held. In 2008 it gained 16.1% while the pair lost 2.2%. From 2020 it scored −0.25 against −0.13. In 2022 it lost 28.9%, about the same as the pair. I chose these spans after the test, so they describe the result and test nothing.
- **The years before `VNQ` had a year of bars also cost it.** Until late 2005 the rule held only `TLT`, while the benchmark bought `VNQ` when it listed. Without those years the gap is small: +0.27 against +0.29.
- **The gap is well inside the noise.** Over 23 years, the standard error of a Sharpe ratio is about 0.2. So the test does not show that equal risk is worse than equal shares. It shows no gain.

The largest drawdown moved from the property crash to the rise in yields after 2020. Equal risk exchanged one concentrated risk for another, because the rule holds more of the fund that a rise in yields hurts most.

## What it had to do without

- **Leverage.** The source levers the balanced book up to the market's volatility. This rule can't, so it gives up return for its lower risk.
- **Years of rising yields.** The sample has one such period, from 2021. Treasury yields from 1961 and a REIT index from before 2004 would add more. The first is under `wanted` in the spec.

No literature issue was opened, because `docs/literature/` already reviews each source.

**Note, 2026-12-29.** [`vnq-tlt-while-treasuries-hedge`](vnq-tlt-while-treasuries-hedge.md) revises this unit, so the family now has three trials. This unit's deflated Sharpe ratio falls from 0.888 to 0.871. Its verdict stays **rejected**.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.80% | +4.87% |
| Sharpe ratio, net | +0.306 | +0.312 |
| Maximum drawdown | -38.1% | -38.1% |
| Costs, of capital | 3.5% | 0.7% |
| Deflated Sharpe ratio | 0.871 | 0.890 |

The verdict does not change.
