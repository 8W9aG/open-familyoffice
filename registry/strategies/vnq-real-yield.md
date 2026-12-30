# REITs when the real yield falls

Draw `draw-1203093640`: an explore draw for a daily strategy in the equities market. The draw suggested VNQ first among the tickers, and no strategy holds VNQ for more than a day yet. This thesis was written before any test.

## In brief

- **Claim:** REITs fall when the real yield rises, and real yields move in long trends.
- **Rule:** Each day, hold VNQ if the 10-year TIPS yield is below its level 20 days before, else bills.
- **Result:** Sharpe +0.20 against VNQ's +0.37 from 2004 to 2026, with a drawdown of 49% against 73%; rejected.

## The claim

At the start of each day, hold VNQ if the 10-year TIPS yield (FRED's `DFII10`) is lower than it was 20 daily bars before, which is about four weeks. Hold bills otherwise. This rule earns more after costs than holding VNQ, with a smaller drawdown, because it is out of REITs during the long rises in the real yield.

## The mechanism

A REIT owns buildings whose rents are fixed by leases for some years, and it pays most of its income out. So its shares behave in part like a long bond. Its properties are valued at a capitalisation rate, which moves with the yield on safe bonds. Also, a REIT borrows to buy properties, so a higher yield increases its cost of debt. Both effects make the price of a REIT fall when long yields rise. The real yield is the part of the long yield that a real asset's rents do not offset through inflation. So the real yield is the rate that should matter most for the value of a building.

Banati, van Hofwegen, Wander and Tremblay (2015) find that equity REIT returns have a positive beta to the bond market, from December 1994 to December 2014. They find that this interest rate risk increased over time. Their result is about the same period. This thesis adds a claim that their report doesn't make. Real yields move in long trends, because the Federal Reserve's policy moves in long cycles. So a real yield that fell over the last four weeks will probably go on falling over the next days. If so, the sign of the last four weeks' change forecasts the next day's REIT return.

The traders who lose to the rule are the holders of REITs who stay in them through a rise in rates, and the buyers of yield who come in late after a rate cycle has turned.

## The sources

- Banati, G., van Hofwegen, L., Wander, S. and Tremblay, S. (2015). *Interest Rate Risk of Real Estate Investment Trusts.* NYU Stern MSRM capstone report, May 2015. <https://www.stern.nyu.edu/sites/default/files/assets/documents/Interest%20Rate%20Risk%20of%20REITs_0.pdf>. The PDF was fetched by a web-fetch subagent, and its text was extracted locally. Its sector regressions cover December 1994 to December 2014, so its sample end is 2014-12-31. It states its publication only as "May 2015", with no day, so the spec gives only the sample end. Its executive summary says: "our results identify a general trend indicating increasing interest rate risk in REIT returns over time". It also finds that the equity market explains equity REIT returns better than its bond factor does. It measures rates with a bond-market factor, not with the real yield.
- Pierzak, E. F. (2025-02-21). *REITs Typically Post Positive Returns in Rising and Falling Interest Rate Environments.* Nareit. Read through a web-fetch subagent. From quarterly data from 1992 to Q4 2024, REITs posted positive four-quarter total returns in 78.0% of the periods of rising 10-year yields, and in 78.1% of the periods of falling yields. It says the economy is the main driver. It also says that "Since 2022, REIT performance has generally followed an inverse relationship with Treasury yield movements." This is the evidence against the thesis.
- The 20-bar window is the one that `gold-real-yield` used, so it was not tuned here. The daily horizon is the draw's.

## The exact rule

- Ticker: `VNQ`, the Vanguard Real Estate ETF, from Yahoo Finance.
- Series: `DFII10`, the market yield on 10-year Treasury inflation-indexed securities, from FRED, as known at each time (ALFRED's vintages). It starts in 2003.
- Horizon: daily. The rule acts once each day.
- Signal: hold VNQ when `DFII10 − lag(DFII10, lookback) < zero`, with `lookback: 20` and `zero: 0`.
- Sizing: VNQ has the whole book when held. Otherwise the book is in bills.
- Benchmark: the default, VNQ bought and held. The harness also compares SPY, the equities market's competitor.
- Source: Banati et al. (2015), with a sample end of 2014-12-31. So the span from 2015 is out of sample.

## The result expected, and what refutes it

Expected: VNQ is held about half of the days. The Sharpe ratio after costs is above VNQ's, and the max drawdown is smaller than VNQ's, mostly from being out of REITs in 2013 and 2022.

Refuted if its mean excess return over VNQ after costs and tax is at or below zero, or if its deflated Sharpe ratio is below the harness's level. Nareit's finding that REITs gained as often in rising-yield periods as in falling ones predicts this refutation. A daily rule trades more often than the weekly `gold-real-yield`, so costs may also refute it.

## The result

The test: `scripts/backtest.py vnq-real-yield`, on Yahoo Finance's daily bars of VNQ from 2004-10-01 to 2026-12-02 (5,578 periods), trading once each day. FRED's `DFII10` was read as known at each time. Idle cash earned FRED's three-month bill rate, and UK tax applied.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.247 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over VNQ after costs and tax is −0.000444 a period.

| Metric | Strategy, net | VNQ bought and held |
| --- | --- | --- |
| Total | −51.6% | +324.4% |
| A year | −3.2% | +6.7% |
| Volatility | 20.5% | 28.2% |
| Sharpe ratio | −0.14 | +0.31 |
| Max drawdown | −68.2% | −73.5% |

The rule was in VNQ on 50.7% of the days, near the half that the thesis expected. Turnover was 10.2% a rebalance. Costs, summed over the run as a share of capital, were 123.2%, and they take 126% of the Sharpe ratio before costs, far over Carver's limit of a third. Its beta to VNQ was 0.53.

**After the source.** Before the sample end of Banati et al. (2015), 2014-12-31, the rule's Sharpe ratio was +0.02 against VNQ's +0.42. After it, over 2,997 periods, it was −0.19 against VNQ's +0.33. The edge was absent on both sides of the date.

**The thesis did not hold.** Its drawdown was a little smaller than VNQ's, but its Sharpe ratio was far below VNQ's, and its mean excess after costs and tax was below zero, which is the refutation that the thesis stated. Even before costs, the rule's Sharpe ratio was small, so the sign of the last four weeks' change in the real yield did not pick the better days for REITs. This agrees with Nareit's finding that REITs gained as often while yields rose as while they fell. The daily horizon then made it worse: the signal flips often near zero, and each flip pays the spread on VNQ. The same-period relation in Banati et al. isn't tested here, and this result doesn't refute it. The weekly `gold-real-yield` gave the same pattern on gold, with less cost.

## What it did without

- VNQ's own spread: no page states one, so the harness estimates it from daily ranges (`open_familyoffice/costs/spreads.py`). That estimate is mostly volatility, and it may overstate the cost. The `wanted` entry asks for quoted spreads.
- `DFII10` starts in 2003, so the test can't cover the REIT cycles before then.

## Literature issues

- Banati, van Hofwegen, Wander and Tremblay (2015): issue #1635.
- Pierzak (2025), Nareit: issue #1636.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.65% | +3.24% |
| Sharpe ratio, net | -0.202 | +0.204 |
| Maximum drawdown | -70.0% | -49.0% |
| Costs, of capital | 123.5% | 31.6% |
| Deflated Sharpe ratio | 0.003 | 0.475 |

The verdict does not change.
