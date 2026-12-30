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
