# High-yield bonds, out only after a week of falling stocks

Draw `draw-1203031019`: a revise draw of `hyg-equity-lead`, a weekly strategy. This thesis was written before any test. It is a new trial in the family `hyg-equity-lead`.

## In brief

- **Claim:** Stock returns lead high-yield bond returns, most after large moves in stocks.
- **Rule:** Hold HYG at all times, except hold bills when SPY's 5-day return is below -2%.
- **Result:** Sharpe -0.08 against HYG's +0.25 from 2007 to 2026, with a drawdown of 27% against 35%; rejected.

## What failed in hyg-equity-lead

`hyg-equity-lead` held HYG after a week in which SPY rose, and bills otherwise. It was rejected: its net Sharpe ratio was -0.37 against HYG's +0.25. Costs took 171% of its Sharpe ratio before costs, which was about +0.5. It was out of HYG 42% of the time, so it switched in and out about every other week. Most of those switches followed small moves in SPY, which carry little news. This revision addresses the costs: it trades only after the weeks with the most news.

## The claim

Stock returns lead the returns of high-yield corporate bonds, and the lead is largest after large moves in stocks. So hold HYG, the iShares high-yield corporate bond ETF, at all times except when SPY's return over the last 5 daily bars is below -2%. Then hold three-month bills. The rule earns more per unit of risk than HYG bought and held, after costs.

## The mechanism

A high-yield bond is close to equity: its value moves with the issuer's assets, as the stock does. News reaches the stock market first, because stocks trade more, at lower cost, on exchanges. High-yield bonds trade over the counter, seldom, at wide spreads, so their prices take days to catch up. A small weekly move in SPY is mostly noise, and the bonds' lag after it is small. A fall of more than 2% in a week is news about default risk, and high-yield bonds price that news slowly. So a rule that leaves HYG only after such weeks keeps most of the lead's value and pays for far fewer switches. The ones who lose are holders who sell high-yield bonds late, after the stock market has already fallen.

## The sources

- Kwan (1996), "Firm-specific information and the correlation between individual stocks and bonds", Journal of Financial Economics 40(1), 63–80. It reports that a firm's stock returns lead its bond returns. Its page could not be read in `hyg-equity-lead` (ScienceDirect refused the fetch), so its sample end was not read. The split for the out-of-sample check is at its publication year, 1996, before HYG's listing in 2007, so the whole HYG span is after it. Issue 1483 asks for its review.
- Downing, Underwood and Xing (2009), "The relative informational efficiency of stocks and bonds: an intraday analysis", Journal of Financial and Quantitative Analysis 44(5). It reports that stocks lead high-yield bonds more than investment-grade ones. It was not read (JSTOR served a challenge page). Issue 1484 asks for its review.
- `hyg-equity-lead`: the unit this revises. Its Sharpe ratio before costs, about +0.5, above HYG's +0.25, is the reason to try a rule that trades less.

## The exact rule

- Ticker traded: HYG.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on HYG keeps it out of the book (#1411).
- Horizon: weekly, on daily bars.
- Signal: hold while `return(ticker(SPY), lookback) >= drop`, with `lookback: 5` daily bars and `drop: -0.02`. The lookback is the same as in `hyg-equity-lead`. The level of -2% is my choice, not the sources'. It is about one standard deviation of SPY's weekly return, so it should leave HYG in roughly one week in six. It was chosen before the test and was not searched.
- Sizing: the whole book long HYG while the signal holds, else bills.
- Benchmark: HYG bought and held, set with `benchmark: HYG`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above HYG's, with a smaller drawdown, because the rule is out of HYG in the weeks after large falls in stocks, such as late 2008 and March 2020, and costs take less than a third of its Sharpe ratio before costs.

Refuted if the net Sharpe ratio over HYG's listed span is at or below HYG's, or the deflated Sharpe ratio (over the family's trials) is below the harness's level, or costs take more than a third of its Sharpe ratio before costs.

## The result

**Rejected.** Run on 2007-04-17 to 2026-12-02, 4,940 daily periods, from HYG's first bar. Two trials in the family `hyg-equity-lead`.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | +0.6% | +3.8% |
| Volatility | 8.1% | 10.8% |
| Sharpe ratio | -0.08 | +0.25 |
| Max drawdown | -27.2% | -35.2% |

- The deflated Sharpe ratio is 0.529 over 2 trials, below the level of 0.95. StepM does not reject zero alpha. Its mean excess over HYG held is -0.000129 a period after costs and UK tax.
- It is in HYG 85% of the time, as expected (about one week in six out), with a turnover of 5% a rebalance, half of `hyg-equity-lead`'s 10%.
- **Costs still killed it.** Costs summed to 34% of capital, against 46% for `hyg-equity-lead`, and took 66% of its Sharpe ratio before costs, against 171%. That is still twice Carver's limit of a third. So trading less cut the costs, but the edge before costs shrank with them: the weeks after a fall of more than 2% did not hold most of the lead's value.
- The drawdown is shallower than HYG's, -27.2% against -35.2%, as the thesis expected. But its return a year fell more than its risk did. The weeks out were not broken down, so whether they also missed the rebounds is not known.
- The cost still rests mostly on the harness's estimate of HYG's spread from its daily ranges before 2024. That estimate is widest in the volatile weeks after which this rule leaves HYG. So the cost may be overstated, but the test can't tell by how much.
- **After the source** (Kwan 1996, split at 1996-12-31): the whole run is after it. On the harness's out-of-sample measure, its Sharpe ratio there is +0.11 against HYG's +0.40, and its mean excess is below 0.
- The rerun of the family gives `hyg-equity-lead` 2 trials. Its verdict stays rejected.

The thesis is refuted: the net Sharpe ratio is below HYG's, the deflated Sharpe ratio is below the level, and costs take more than a third of the Sharpe ratio before costs.

## What it had to do without

- Neither source could be read in `hyg-equity-lead`, and they were not fetched again. So the size of the lead after large falls, which this revision assumes, was not checked against them. The -2% level is my choice.
- HYG's quoted spread before 2024. The `wanted` entry asks for it.

## Literature issues opened

None. Kwan (1996) and Downing, Underwood and Xing (2009) already have open issues, 1483 and 1484.
