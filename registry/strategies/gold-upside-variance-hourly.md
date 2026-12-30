## In brief

- **Claim:** Gold earns its return while its rises are more violent than its falls.
- **Rule:** Each hour, hold GLD while the variance of its rising hours over a month is above that of its falling hours, else bills.
- **Result:** Sharpe +0.45 against buy and hold's +0.49 from 2004 to 2026, with a drawdown of 24% against 46%; candidate.

## The claim

Gold earns its return while its rises are more violent than its falls. So a book that holds GLD only while the variance of its rising hours is above that of its falling hours, over the last month, earns a higher Sharpe ratio than GLD bought and held. It also has a smaller drawdown.

## Why this test

The draw (`draw-1230194843`) is an explore draw for commodities at the hourly horizon. The suggested ideas for AAAU, another gold fund, include a volatility-managed trend that cites Baur (2012). That idea is already tested at the daily horizon, as `aaau-vol-managed-trend`. This unit takes the same paper but not the idea. It uses GLD, whose hourly bars go back to 2004.

The hourly gold units so far trade the night, the last half hour, an FOMC statement, the gold/silver ratio, or a shock in another market. `commodity-etf-vol-target-hourly` sizes by total volatility, which treats a violent rise and a violent fall alike. It was rejected, and I knew that before I wrote this. No unit splits an asset's variance into its rising and falling halves. This unit revises none of them, so it names no `family`.

## The mechanism

Stocks turn volatile when they fall. Gold does the opposite: Baur (2012) finds that a rise in gold raises its later volatility more than a fall of the same size. The paper's reading is that investors buy gold as a safe haven, in haste, when they fear something else.

If so, a month of violent rises marks a month of haven buying. Such fear tends to last longer than a few days, and slower holders, such as funds that rebalance monthly or quarterly, buy later. The rule holds gold beside them. A month of violent falls marks forced sales, such as margin calls, and the rule waits in bills. The ones who lose are those who sell gold to the haven buyers too early, and those who hold on through a forced sale.

Two things speak against it:

- **It may be only a trend rule.** A month in which gold rose has more variance in its rising hours almost by construction. The test can't tell the two apart by itself.
- **Baur's result is about volatility, not about return.** The paper doesn't test a trading rule.

## The sources

- **Main source:** Baur (2012), "Asymmetric Volatility in the Gold Market", *The Journal of Alternative Investments* 14(4), read in `docs/literature/asymmetric-volatility-gold.md`. It was published on 31 March 2012. Its sample runs from 1979 to 2011. The review gives no last day, so the spec sets `published` and no `sample_end`.
- **Bollerslev, Li and Zhao (2020)**, "Good Volatility, Bad Volatility, and the Cross Section of Stock Returns", *Journal of Financial and Quantitative Analysis* 55(3), 751–781. It splits each stock's intraday variance into a rising and a falling half, and finds that the difference sorts later stock returns. I read only its abstract, which doesn't say which side earns more. It is about ranking stocks, not timing one asset. So it supports the measure, not this rule's direction.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4) says that the latest build has no usable edge into GLD. The suggested edges as of 2020-01-01 have none into GLD either. The rule uses no edge, and no idea from the GLD report.

## The exact rule

- **Ticker:** GLD, on hourly bars from `alpha-vantage-intraday`, 7 bars a session.
- **The signal:** the variance of the last 147 hourly returns (21 sessions), over the mean square of the falls among them, less 2. The night's move is one of the returns. When rises and falls have equal variance and the mean is near 0, the signal is 0. In general it is about (rising variance − falling variance) / falling variance.
- **Open:** hold GLD at 100% when the signal goes above 0.10, that is when rising variance is about 10% above falling variance.
- **Close:** go to three-month US Treasury bills when the signal is at or below 0, or when the last bar above 0.10 is 147 bars old.
- **Parameters:** `month: 147`, `balance: 2`, `open: 0.10`, `close: 0`. They are a month and round numbers. None is fitted, and no other value was tried.
- **Benchmark:** GLD bought and held.

## The result expected, and what refutes it

Expected: a smaller drawdown than GLD's, mostly from 2013, and a Sharpe ratio close to GLD's. Gold rose for most of the sample, so each month in bills has a cost.

The thesis is refuted if the net Sharpe ratio is at or below that of GLD held, or if the largest drawdown is not smaller.

## The result

I ran the spec once with `scripts/backtest.py gold-upside-variance-hourly`, on 38,754 hourly bars from 2004-12-20 to 2026-12-29. The figures come from `backtests/gold-upside-variance-hourly.json`, and the returns are after costs.

| | This unit | GLD bought and held |
| --- | ---: | ---: |
| Return a year | +6.9% | +9.5% |
| Volatility a year | 12.3% | 17.9% |
| Sharpe ratio | +0.45 | +0.49 |
| Largest drawdown | 23.8% | 45.8% |

- **Verdict label: candidate.** The deflated Sharpe ratio is 0.984 against the level 0.95, over 1 trial, and the drawdown is under the cap of 50%. That test asks only whether the Sharpe ratio is above 0. It does not ask whether the rule beats gold.
- **It does not beat gold.** StepM does not reject a zero alpha. After costs and tax, the monthly Sharpe ratio over bills is 0.08 below buy and hold's (one-sided p = 0.94).
- **The timing is weak evidence.** The book was in gold 48% of the time, over 175 trades. In the exposure null, 24% of random exposures did at least as well (p = 0.241). So it does not qualify for the shared pool.
- **Costs.** They take 10% of the Sharpe ratio before costs.
- **The drawdowns.** The unit's ran from October 2012 to December 2015, and GLD's from September 2011 to December 2015. In 2013 the unit lost 8.7% and GLD lost 28.3%.
- **The price of waiting.** GLD rose 24.0% in 2009, 24.8% in 2020 and 26.6% in 2024. The unit made −5.8%, +1.3% and +5.1%.

**Did the thesis hold?** No. It needed a higher Sharpe ratio and a smaller drawdown. The drawdown is about half of GLD's, but the Sharpe ratio is 0.04 lower, which refutes the thesis.

**After the source.** From Baur's publication on 2012-03-31, the unit's Sharpe ratio is +0.46 against GLD's +0.37. Before it, the ratios were +0.83 and +0.95. The mean return after it is still slightly below GLD's, so the harness does not count the edge as held. The later span starts near gold's peak and holds its long fall, which favours any rule that is often in bills.

## Is it only a trend rule?

Mostly, yes. I made this split after I saw the result, so it is hindsight and not a test. It compares the rule's state with the sign of GLD's own return over the same 147 bars. The returns are simple means a year over bills, before costs, with one standard error in brackets.

| The rule | GLD's last month | Share of bars | GLD over bills |
| --- | --- | ---: | ---: |
| Holds gold | up | 42% | +14.9% (5.9) |
| Holds gold | down | 5% | +2.7% (15.2) |
| Holds bills | up | 13% | −0.9% (10.6) |
| Holds bills | down | 39% | +6.9% (6.1) |

- **The two signals agree in 81% of the bars.** So most of what the rule does, a one-month trend would do too.
- **The difference between the states is about one standard error.** GLD made 13.6% (5.5) a year over bills while the rule held it, and 4.9% (5.3) while it did not.
- **The rule trades less than the trend.** The sign of the month's return switched 1,064 times. The unit made 175 trades, because its band opens and closes at different lines. Before costs, the Sharpe ratio was +0.53 for the rule and +0.46 for the trend. Gold held had +0.51 over the same bars. These gaps are too small to rank them.

## What it had to do without

- **Bars at night.** GLD trades in the US session only. So 21 of the 147 returns are nights, each far larger than an hour's move. They weigh heavily in both halves of the variance. Gold futures trade almost around the clock and would show where in the night the move fell.
- **Quoted spreads before 2024.** GLD pays an estimate from its bars' ranges until then.

The spec has no `wanted` entry, because neither would change the finding that the signal is mostly a trend.

## Literature issues opened

- Bollerslev, Li and Zhao (2020), on good and bad volatility (#5025).

Baur (2012) has a page in `docs/literature/`.
