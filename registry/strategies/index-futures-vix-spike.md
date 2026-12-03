# Equity index futures for a week after a VIX spike

Draw `draw-1203020814`: an exploratory weekly futures strategy. The draw suggested CL, 6E, NQ, ES and LE, the futures that no strategy holds at a weekly horizon.

## In brief

- **Claim:** Equity futures earn more in the week after the VIX closes far above its yearly level.
- **Rule:** Hold ES and NQ futures for a week after a VIX spike, else bills.
- **Result:** Sharpe +0.12 against buy and hold's +0.26 from 2000 to 2026, with a drawdown of 43% against 70%; rejected.

## Thesis

**The claim.** In the week after the Cboe VIX closes far above its level over the past year, E-mini S&P 500 (ES) and E-mini Nasdaq-100 (NQ) futures earn more per week held than they do in other weeks. So a rule that holds them only in those weeks earns a better risk-adjusted return than holding them all the time.

**The mechanism.** A VIX spike means that investors pay much for protection against a fall. Vol-targeting funds, risk-parity books and leveraged traders who meet margin calls must sell equities into the spike, whatever their view. Dealers and other liquidity providers who buy from them want a higher expected return for that risk. As the fear goes away, prices go back up, and those who sold under constraint lose that return to those who bought.

**The sources.** Banerjee, Doran and Peterson (2007), "Implied volatility and future portfolio returns", *Journal of Banking & Finance* 31(10), report that the level of VIX predicts the 30- and 60-day returns of US stock portfolios, with high VIX before high returns. Giot (2005), "Relationships between implied volatility indexes and stock index returns", *Journal of Portfolio Management* 31(3), reports that very high VIX levels come before positive forward index returns. Neither paper's text could be read here: ScienceDirect refused the fetch (403) and PM Research needs a login. So the rule below is our own reading of their claim, not their exact rule. The spec gives the publication year of the main source from its citation, 2007, and no sample end, because no text that states it was read.

**The exact rule.** At the start of each week, read the z-score of FRED's VIXCLS over its last 252 daily values: (VIX − mean) / standard deviation. When it is above 1, hold ES and NQ long in equal halves for the week. Otherwise hold three-month Treasury bills.

- `window: 252`, the past year of VIX values.
- `entry: 1`, one standard deviation above the mean.

**The result expected.** The rule holds the futures in about one week in six. Its Sharpe ratio is above that of ES and NQ held all the time (the benchmark, 1/N of the two), and its mean return per week held is above the benchmark's mean weekly return.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean return in held weeks at or below the mean of all weeks. In particular, losses in long high-VIX spans such as late 2008, when VIX stayed high while the index kept falling, that are larger than the gains after short spikes.

## Result

**The test.** `scripts/backtest.py index-futures-vix-spike`, one trial, on Yahoo's continuous ES and NQ front months and FRED's VIXCLS, from 2000-09-26 to 2026-12-02 (6,611 daily periods, rebalanced weekly). The benchmark is 1/N of ES and NQ held all the time.

**The verdict: rejected.** The thesis did not hold.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +2.6% | +5.2% | +4.7% |
| Sharpe ratio | +0.12 | +0.26 | +0.32 |
| Max drawdown | −43.2% | −69.5% | −71.9% |

- The rule held the futures 16.2% of the time, about one week in six, as expected.
- Its mean excess over the benchmark is −0.000155 a period after costs. Its Sharpe ratio over bills is 0.007, so the weeks it held earned about as much as bills.
- DSR is 0.896 against the level 0.95. StepM does not reject a zero alpha. Costs take 37% of its Sharpe ratio before costs, over Carver's limit of a third.
- It halves the drawdown of buy and hold, but only because it is out of the market most of the time. It still lost 43% while VIX stayed high in 2008, the span that the refutation named.

**After the source.** The split is at the publication, 2007-12-31. Before it, the rule's Sharpe ratio was +0.29 against the benchmark's −0.13, with a positive mean excess. After it, the Sharpe ratio was +0.22 against the benchmark's +0.54, with a mean excess of −0.00032 a period, over 4,761 periods. So the edge that the earlier span showed did not last after the paper. The benchmark lost money before the split, so a rule out of the market most of the time could lead it then without any gain after spikes. This run doesn't separate the two.

**What it had to do without.**

- Yahoo's front months carry unadjusted roll jumps (#464), and ES has 3 suspect moves, the first on 2007-02-27.
- Neither source could be read, so the rule is our reading of their claim, and the spec has no sample end.
- A one-week hold may be too short. The thesis reads the main source as about 30- and 60-day returns, from its citation, not its text.

**Datasets that would help.** None that would change this result. A back-adjusted futures series (Norgate Futures, already registered) would remove the roll jumps.

**Literature issues.** Banerjee, Doran and Peterson (2007) and Giot (2005), #1538 and #1539.
