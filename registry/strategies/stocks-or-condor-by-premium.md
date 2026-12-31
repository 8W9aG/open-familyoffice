# Hold stocks after a wide variance premium, the iron condor after an ordinary one, and bills after none

Draw `draw-1231184910`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the tenth trial of the `cboe-cndr-variance-premium` family.

## The claim

At the start of each quarter, take the premium: the VIX less the volatility that `SPY` realised over the last 21 trading days. Its size chooses one of three holdings:

- **Wide,** above its own five-year median: hold `SPY`.
- **Ordinary,** above zero but not above that median: hold `CBOE-CNDR`, the copied Cboe S&P 500 Iron Condor Index.
- **None,** at or below zero: hold three-month Treasury bills.

After costs, this earns a higher Sharpe ratio than `SPY` and `CBOE-CNDR` held in equal shares, and than `SPY` held.

## What failed in the drawn unit, and what this changes

The drawn unit holds the condor while the premium is wide, and bills otherwise. The harness rejected it, with a Sharpe ratio of +0.02 against +0.08 for the condor held. Its write-up gives these reasons:

- **The source predicts stock returns, and the condor holds almost no stocks.** A sharp rise costs the condor's seller as a sharp fall does. So a forecast of higher stock returns is not a forecast of a better condor.
- **It held the condor in the wrong state.** Four of the condor's five worst quarters started with a wide premium.
- **The condor pays little,** so a filter alone can't add much. The write-up asks the next revision to change the position.

This revision matches each position to the forecast. A wide premium forecasts a high return on stocks, so the rule holds the stocks themselves. The condor is held only when the forecast is modest and options still cost more than realised volatility.

`sell-calls-ordinary-premium` read the same three states. It held stocks in all of them, with a call sold in the ordinary one, and tied with `SPY`. This rule is different, because it leaves the stock market in two of the three states. So it tests the source's forecast of stock returns directly, which no member of the family has done.

## The mechanism

- **Wide.** After a scare, investors pay up for protection and demand a high return to hold stocks. Bollerslev, Tauchen and Zhou (2009) find that a larger premium predicts a larger return on the S&P 500, and that the fit is best at one quarter. The holder of stocks is paid by the investors who sell after the scare.
- **Ordinary.** Stocks have a modest forecast, so holding them in full is paid less. An iron condor needs a market that stays between two strikes. Its seller is paid by the hedgers who buy options for more than the volatility that follows.
- **None.** Options cost less than the volatility that stocks now have, so their seller is underpaid. The source's fitted return on stocks is negative here. So the rule holds neither.

The case against it is strong:

- The source's fit is weaker with daily returns than with its five-minute ones. Its sample ends before the autumn of 2008.
- Stocks earn a premium in most quarters. A rule that holds them for less than half of the time gives up much of it, and must choose the quarters well to make up for that.
- The rule buys stocks just after a scare, and a second fall then hits it in full.
- The median asks whether the premium is wide for its time, and the source fits a line through its level.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It is the main source. Its sample ends on 2007-12-31, and it was published on 2009-02-12. Its Section 4.2.2 measures the premium as a difference of volatilities, as this rule does, with a t-statistic of 2.75 at one quarter.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

Neither tests an iron condor, or a line at the median.

**Hindsight.** The condor's place in the ordinary state is fitted to the past. The drawn unit's write-up split the condor's days after its test: over bills, the condor earned +1.7% a year in the ordinary state, +0.4% in the wide one and −1.4% with no premium. That covers 1998 to 2026, which are the years of this test too. So a good result from the condor's part is not evidence. The part on `SPY` is less tainted. I know only that `CBOE-BXMD` lagged `SPY` by 0.38% a quarter after a wide premium, which hints that stocks did well then. I also know that `SPY` rose 20.2% in the second quarter of 2020, when the premium was below zero and this rule holds bills. I have computed no return of `SPY` by the size of the premium.

## What the dependency graph says

`docs/tickers/CBOE-CNDR.md` says that the latest build has no usable edge for that ticker. `SPY` has no report. The thesis uses no edge, and the spec sets no `edges`. The report's ideas are other rules, and this one doesn't come from them.

## The exact rule

- Tickers: `SPY` and `CBOE-CNDR`. Benchmark: the two held in equal shares.
- Rebalance: quarterly, on daily bars. All in one holding, or all in bills.
- Premium: FRED's `VIXCLS`, as known then, less the standard deviation of `SPY`'s last 21 daily changes in the VIX's units.
- `SPY` while the premium is above its median over the last 1,260 bars. `CBOE-CNDR` while it is above zero and at or below that median. Bills otherwise.
- Parameters: `window: 21`, `unit: 0.00062994` (1 / (100 × √252)) and `normal: 1260`, all from the drawn unit. None is tuned, and this draw will try no other value.
- The median needs five years of `SPY`, so the test starts in 1998.
- Each ticker reads the condition on its own bars, and Cboe's bars start some hours before those of `SPY`. So near a line, the two can read VIX values of different days. Then the rule holds both in equal shares, or neither.

## The result expected, and what refutes it

Expected: `SPY` for about 45% of the days and the condor for about 35%. The Sharpe ratio is between 0.45 and 0.60, with a drawdown well below that of `SPY`. The family now has ten trials, so the deflated Sharpe ratio will probably fail.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of the two held in equal shares.
- The Sharpe ratio is at or below that of `SPY` held.
- The mean return of `SPY` over bills is no higher in the quarters that start with a wide premium than in the other quarters. This is the direct test of the source's forecast.
- The rule lands at or below the median of random holdings with the same exposure.
