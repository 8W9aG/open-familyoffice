# Put-writing on the S&P 500 while the VIX curve slopes up

Draw `draw-1224094956`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Leaving a put-writing position while the VIX curve is inverted earns more for each unit of risk than holding it.
- **Rule:** Each day, hold `CBOE-PUT` while the VIX is below the three-month index, and bills otherwise.
- **Result:** Sharpe +0.60 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 24% against 37%; candidate.

## The claim

Each day, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) while the VIX is below Cboe's three-month volatility index. Hold three-month Treasury bills otherwise. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held, with a smaller maximum drawdown.

## The mechanism

The VIX is the volatility that options on the S&P 500 imply over the next 30 days. The three-month index is the same measure over 93 days. In calm markets the near figure is the lower one, so the curve slopes up. The curve inverts when buyers pay more for protection this month than for protection over three months. That happens when a fall is under way.

The seller of a put is paid for carrying the risk of a fall. A put that was sold at the last monthly roll earned a premium fixed at that time. After a fall it is in the money, and it moves almost one for one with the index. So in an inverted curve the seller of an old put carries more risk for no more pay. The rule closes the position then, and opens it again when the near figure drops below the far one.

The other side is the holder who keeps the position through the inversion. That holder is paid if stocks rebound at once, and loses if the fall goes on.

The curve differs from the two signals that this repo has tried on option sellers. Realised variance looks back, so it stays high for a month after a fall. The VIX less realised volatility says whether options are dear, not whether the stress is expected to last. The curve compares two prices of the same day, so it needs no fitted level: the line is where the two are equal.

The case against it is strong. Premiums are richest when the curve is inverted, and stocks often rebound from there. A rule that leaves after the first fall and returns after the rebound pays for both.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003. It covers one 30-day horizon, and leaves the term structure to later work.
- Simon, D. and Campasano, J. (2014). The VIX Futures Basis: Evidence and Trading Strategies. *Journal of Derivatives*. I name it from memory and have not read it for this draw, because this unattended run reads no web page. As I recall, it trades VIX futures on the slope of their curve. It does not test the sale of S&P 500 puts. So it is related work, and not the ground for this rule.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that the curve inverted in the autumn of 2008, in August 2011, in August 2015, in February 2018 and in March 2020, and that stocks rebounded fast after March 2020. I have read the write-ups of the repo's other tests on Cboe indices. One of them, `put-write-variance-managed`, cuts `CBOE-PUT` when its realised variance is high. It gave a Sharpe ratio of +0.57 against +0.51, and it found that `CBOE-PUT` earned most in days of moderate turbulence. So I know that leaving this ticker in turbulence cut its drawdown, and that it cost return. I have computed no return of `CBOE-PUT` by the slope of the curve.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: daily, on daily bars.
- Condition: FRED's `VIXCLS` is below FRED's `VXVCLS`, the three-month index. Hold 100% in `CBOE-PUT` when it is true, and three-month Treasury bills when it is false.
- Timing: the harness reads `VIXCLS` only from the end of the business day after its date, because FRED posts it then (`open_familyoffice/storage/late_posts.py`). `VXVCLS` is not in that list, so the harness would read it a day too early. The rule therefore reads `VXVCLS` one observation back. The two values are then of the same day, and the rule acts about a day after the close that they describe.
- Parameters: `back: 1` is that lag. There is no threshold and no smoothing. None is tuned, and this draw will try no other value.

**Changed on 2026-12-24, after the first run (#4098).** FRED does post `VXVCLS` a day late, so it is now in that list. The rule reads both indices with no lag, and `back` is gone. The aim is the same: two values of the same day.

## The result expected, and what refutes it

Expected: in the market on about nine days in ten, with a drawdown well below the 37% of `CBOE-PUT` held. The return a year is probably lower, because the rule misses part of each rebound. The mean excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The rule does no better than `CBOE-PUT` held at random times with the same exposure: a percentile at or below 50.

## The test

`uv run python scripts/backtest.py put-write-vix-curve`, on 2026-12-24. It ran on daily bars from 2007-12-07 to 2026-12-23 (4,791 periods), with costs, the monthly roll cost and UK tax. It is one trial, and the only one of its family. It ran a second time for the correction below, and the figures here are from that run. This draw also registers the ticker `VXVCLS`, which the rule reads and never holds.

**The correction (#4098).** The first run read `VXVCLS` one observation back, because the harness did not know that FRED posts it late. That lag was right only where ALFRED, FRED's archive, dates a value on its own day. From 2011 to 2017 ALFRED dates many values on the day of the post. There the lag made the three-month index a day older than the VIX. By my count, the two values were of the same day on 3,870 of the 4,791 decisions. They now are on 4,750.

| | First run | Now |
| --- | --- | --- |
| Return a year, net | +6.1% | +6.3% |
| Sharpe ratio, net | +0.56 | +0.60 |
| Max drawdown | −23.8% | −23.5% |
| Times out of the market | 174 | 134 |
| Percentile against random times | 25th | 30th |
| Verdict | candidate | candidate |

The position differs on 66 days. I made the change for the dates and not for the result, but I had seen the first result.

**The signal is older than the thesis said.** I wrote that the rule acts about a day after the close that it reads. The record shows two sessions: a trade at Thursday's close reads the curve of Tuesday's close. FRED posts Wednesday's VIX during Thursday, and the harness counts it only from the end of that day. The two indices are of the same day, as the thesis asked. The position agrees with that signal on more than 99% of days.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.995 over 1 trial against the level of 0.95, and StepM rejects a zero alpha at a family-wise error of 10%. Those checks compare the rule with bills. The checks on what the timing adds both fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.004 above that of `CBOE-PUT` held (one-sided p = 0.47). Its mean excess is −0.0057% a day.
- **Random times with the same exposure:** the rule is at the 30th percentile (p = 0.70). So it does not qualify for the shared pool.

| 2007 to 2026 | The rule, net | CBOE-PUT held |
| --- | --- | --- |
| Total | +221.0% | +248.2% |
| Return a year | +6.3% | +6.8% |
| Volatility | 8.7% | 13.9% |
| Sharpe ratio | +0.60 | +0.52 |
| Max drawdown | −23.5% | −37.2% |

These figures are net of costs and before UK tax. The rule was in the market on 90% of days. Its alpha after the Fama–French five factors and momentum is +2.2% a year (standard error 1.5%).

**By span.** These are my own computations from the record's daily returns, over bills, times √252. So their level differs from the table above. The standard error is of the gap, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, CBOE-PUT | Standard error of the gap | Drawdown, the rule | Drawdown, CBOE-PUT |
| --- | --- | --- | --- | --- | --- |
| December 2007 to 2009 | −0.04 | +0.01 | 0.64 | −23.5% | −37.2% |
| 2010 to 2014 | +0.86 | +0.76 | 0.27 | −12.1% | −14.7% |
| 2015 to 2019 | +0.44 | +0.56 | 0.17 | −10.0% | −15.6% |
| 2020 to 2026 | +0.71 | +0.47 | 0.29 | −15.2% | −28.9% |
| All | +0.58 | +0.43 | 0.18 | −23.5% | −37.2% |

**Did the thesis hold?** No. The third refutation came true: random timing with the same exposure usually did better. The first two did not, but they are weak evidence for the rule.

- **`CBOE-PUT` was not worse while the curve was inverted.** On the 488 days out, it earned 7.6% a year over bills, with a standard error of 18%. On the 4,303 days in, it earned 5.9%, with a standard error of 2.0%. The days out were far more volatile, at 34% a year against 9%. So the curve predicted risk, and it did not predict a loss.
- **Three exits carry the benefit.** The rule left `CBOE-PUT` 134 times. It avoided a fall of 23% from September to December 2008, one of 9% in August 2011, and one of 14% from February to April 2020. `CBOE-PUT` rose in 89 of the 134 exits. The thesis says that I knew of all three before the test.
- **Most exits were noise.** About half of them lasted one day, and 104 lasted three days or fewer. The switches cost about 0.25% a year. The rule would trail `CBOE-PUT` in return without that cost too.
- **The smaller drawdown needs no timing.** A constant 63% in `CBOE-PUT` has the rule's volatility and a drawdown of 24.2%, against the rule's 23.5%. That figure leaves out the costs of rebalancing. The constant share has the lower Sharpe ratio, +0.43 against +0.58, but that gap is within one standard error.
- **It is no clear gain on the simpler rule.** Over the same days, `put-write-variance-managed` has a Sharpe ratio of +0.56 on this basis, against +0.58, and a drawdown of 14%. Its daily returns have a correlation of 0.80 with this rule's.

The case against the rule that the thesis names is the one that the data show: the rule often left after the fall and missed the rebound.

## What it had to do without

- **The curve on the day of the trade.** With FRED's posting time, the signal is two sessions old. A crash moves faster than that. Cboe publishes both indices during the day, so a live rule could act sooner. The spec lists that source under `wanted`.
- **Prices before December 2007.** The three-month index starts then on FRED. So the sample has two large crashes, and the result rests on them.
- **First releases before June 2011.** FRED's archive has the first vintage of `VXVCLS` on 2011-06-06. The harness estimates when each earlier value became public.
- **A roll cost for each month.** `roll_bps` is a mean of 2008 to 2026, so it is too low in a crisis. The rule holds bills in much of a crisis, so this favours the benchmark more than the rule.

## Literature

The review of Carr and Wu (2009) is in `docs/literature/`. Simon and Campasano (2014) has none, so this draw opens #4095.
