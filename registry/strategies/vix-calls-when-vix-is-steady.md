# Buy VIX calls on stocks only while the VIX itself is steady

Draw `draw-1228143445`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## The claim

Always hold the S&P 500, and add VIX calls only while the VIX has moved little for its recent past. Each day, read the volatility of the VIX over its last 63 values. While it is at or below its own one-year median, hold `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise hold `SPY`, with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

- **The volatility of the VIX sets the price of a VIX call.** An option on a stock costs more when the stock is expected to move more. In the same way, a VIX call costs more when the VIX is expected to move more.
- **Sellers look back.** If they set the price from the recent movement of the VIX, the call is cheap after a steady quarter.
- **A jump in the VIX does not need a restless VIX first.** A shock from outside the market can come in a steady quarter. A call bought before it is then worth many times its cost.
- **After a shock, hedgers pay up.** They want the calls most when the VIX has just moved a lot. The VIX then tends to fall back, and the calls expire with no value.
- **Who loses.** In a steady quarter, the seller who asks too little does. In a restless one, the hedger who buys late does, and the rule declines to be that buyer.

**The case against the rule.**

- Movement in the VIX clusters. A steady VIX may be steady because no shock is near, and the calls are then cheap for a good reason.
- A crisis with several waves, such as 2008, has a restless VIX before its worst month. The rule may then hold no calls in October 2008.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. A steady VIX is often a low VIX, so the rule may hold the index in many months when it has no calls.
- The index buys its calls once a month. A daily switch often buys calls that are one to three weeks old.

## The sources

- **Huang, D., Schlag, C., Shaliastovich, I. and Thimme, J. (2019).** Volatility-of-Volatility Risk. *Journal of Financial and Quantitative Analysis* 54(6). It has no review in `docs/literature/`. This was an unattended run with no web access, so I cite its main finding from memory and have not read it for this draw. As I recall it, the volatility of the VIX carries a price of its own, and a high value comes before low returns on delta-hedged index and VIX options. I give its year of publication and no sample end. The paper reads the volatility that VIX options imply. The step to the VIX's past movement, and to this rule, is my own.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the cost of insurance on S&P 500 volatility on average.

**Related units.** `vix-calls-when-curve-flat` and `vix-calls-tight-financial-conditions` switch between the same two holdings, by the VIX curve and by credit conditions. The first was refuted. Each rests on another signal and source, so this unit starts its own family. No unit in the registry reads the volatility of the VIX. This is still the third timing rule tried on the same pair, and the ledger's count for this family does not show that.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020. The write-up of `vix-calls-when-curve-flat` shows that March 2020 alone carried that rule.
- I know that February 2020 came after a mostly quiet winter, so I expect the rule to hold the calls into that crash. I expect it to miss some or all of October 2008. I have not computed the signal on any date.
- I have not computed any return of this switch before this commit.

## What the dependency graph says

`SPY`, `CBOE-VXTH` and `VIXCLS` have no report in `docs/tickers/`, and the build as of 2020-01-01 suggests no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** daily, on daily bars.
- **Signal:** the standard deviation of the one-day changes in FRED's `VIXCLS` over its last 63 values, as known at each decision. FRED posts each value late, so the newest one is about two sessions old.
- **Rule:** when the signal is at or below its median of the last 252 values, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `quarter: 63` and `year: 252`. A quarter is longer than the usual month because each switch costs a spread, and a shorter window would switch more often. The median needs no level to tune. This draw will try no other value.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

`CBOE-VXTH` starts on 2006-03-31, so the test holds both 2008 and 2020.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` on 45% to 60% of days, 5 to 15 switches a year, and a Sharpe ratio from 0.05 below that of `SPY` to 0.15 above it. March 2020 will probably decide the sign. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.
- That last gap is no longer above zero when March 2020 is left out. Then one month, and not the signal, makes the result.
