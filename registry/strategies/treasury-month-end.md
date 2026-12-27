# Treasuries in the last days of the month

Draw `draw-1202040735`: an explore draw for a daily strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Treasuries rise in the last days of the month, so hold them only then.
- **Rule:** Hold IEF while three or fewer trading days remain in the calendar month, else bills.
- **Result:** Sharpe -0.63 against IEF's +0.21 from 2002 to 2026, with a drawdown of 20% against 25%; rejected.

## The claim

Treasury notes earn an excess return in the last few trading days of each month, when bond index funds buy to match their index's month-end duration extension. So hold IEF, the 7–10 year Treasury ETF, over the last 3 trading days of each month, through the month's last close, and hold bills otherwise. The book earns more than bills after costs.

## The mechanism

Bond indices rebalance on the last day of each month: they add the newly issued notes, which lengthens the index's duration. Funds that track the index must buy duration at the month-end close, and they buy it in the days before. That predictable demand lifts prices before the month ends, and the effect fades once it passes. The ones who lose to the rule are the index funds that buy at the month-end price, and those who sell to them.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton: <https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf>. Only summaries were read: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end and selling on it, tied to benchmark index rebalancing.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market: <https://libertystreeteconomics.newyorkfed.org/2024/09/end-of-month-liquidity-in-the-treasury-market/>. Only summaries were read: the effect has grown over time and was essentially absent in the daily data before 2015.
- Etula, Rinne, Suominen and Vaittinen (2020), *Review of Financial Studies* 33(1), 75–: month-end price pressure from institutional liquidity needs. Its title and pages weren't checked.

## The exact rule

- Ticker: IEF (registered in this PR), Yahoo's daily bars.
- Horizon: daily.
- Signal: hold IEF while the trading days left in the calendar month, counting the current one, are at most `days: 3`. The operator `month_end(weekdays)` was added for it in #1205: it counts weekdays, so an exchange holiday counts as a trading day.
- Sizing: the whole book in IEF while the signal holds, else bills.
- Benchmark: IEF bought and held (`benchmark: IEF`).

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs, small in size, about 15 to 20 bp a month held, larger after 2015.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a month, so costs matter.

## The result

The test: `scripts/backtest.py treasury-month-end`, on Yahoo's daily IEF from 2002-07-31 to 2026-12-01 (6,124 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.692 against the level 0.95, over 1 trial. The mean excess over IEF after costs and tax is −0.000110 a period.

| Metric | Strategy, net | IEF bought and held |
| --- | --- | --- |
| Total | +5.9% | +103.9% |
| A year | +0.2% | +3.0% |
| Volatility | 2.7% | 6.8% |
| Sharpe ratio | +0.10 | +0.47 |
| Max drawdown | −18.6% | −24.5% |

Mean gross exposure was 13.9%, about 3 days in 21. Costs came to 47.8% of capital, 88% of the Sharpe ratio before costs. Its Sharpe ratio over the bill rate is negative.

**The thesis did not hold.** Its refutation was a mean excess over bills after costs at or below zero, or a DSR under the level, and both apply. Before costs the held days earned more than bills: the costs take 88% of a positive Sharpe ratio. So the month-end days were good for Treasuries, as the paper says, but not by enough to pay for two trades a month on these costs.

**The costs are likely overstated.** IEF has no quoted spread in the registry, so its spread comes from the range estimator, which #1175 found measures volatility, not the spread. iShares publishes IEF's median bid/ask spread, which could be added as SPY's and TLT's are. The sample before 2015, when the New York Fed finds the effect was absent in daily data, is more than half of the run, and wasn't split out here.

## What it did without

- **A quoted spread for IEF.** Its spread is estimated (#1175).
- **An exchange holiday calendar.** The count is of weekdays, so a month-end holiday counts as a trading day (#1203).
- **The papers.** Only summaries of Hartley and Schwarz (2019) and the New York Fed post were read.
- **A split at 2015.** The effect's growth after 2015 wasn't tested.

## Literature issues opened

- Issue #1207: Hartley & Schwarz (2019), with the New York Fed's 2024 post.
- Issue #1203, not literature: the month-end operator, added in #1205.

## Note, 2026-12-27: the rule held other days than the thesis names

The thesis is to hold the last three trading days through the month's last close. The rule did not do that. A daily rule reads the bars closed by the start of day d, fills at d's close, and earns the return of day d + 1. So `month_end(weekdays) <= 3` earned the return of the month's last session and of the first two sessions of the next month. In the record, the 851 held sessions are 266 last sessions, 292 first sessions and 293 second sessions. So this result does not test the thesis, for or against. The text above describes the days wrongly, and the verdict stays *rejected*.

`tlt-month-end-last-three-sessions` tests the thesis on the right days, on TLT. It is rejected too, with a deflated Sharpe ratio of 0.680 over the family's seven trials.
