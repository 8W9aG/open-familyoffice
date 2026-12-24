# Put-writing on the S&P 500 while the VIX curve slopes up

Draw `draw-1224094956`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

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

## The result expected, and what refutes it

Expected: in the market on about nine days in ten, with a drawdown well below the 37% of `CBOE-PUT` held. The return a year is probably lower, because the rule misses part of each rebound. The mean excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The rule does no better than `CBOE-PUT` held at random times with the same exposure: a percentile at or below 50.
