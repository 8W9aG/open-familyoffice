# Sell calls on the S&P 500 only while the variance premium is ordinary

Draw `draw-1227130431`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the seventh trial of the family of `cboe-cndr-variance-premium`.

## The claim

At the start of each quarter, take the premium: the VIX less the volatility that `SPY` realised over the last 21 trading days. While the premium is above zero but not above its own five-year median, hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold each month. Otherwise hold `SPY` with no call sold. After costs, this earns a higher Sharpe ratio than `SPY` held, and than `CBOE-BXMD` held.

## What failed in the drawn unit, and what this changes

The drawn unit holds `CBOE-CNDR`, an iron condor, while the premium is above its median, and bills otherwise. The harness rejected it, with a Sharpe ratio of +0.02 against +0.08 for the condor held. Its write-up gives three reasons:

- **The position paid nothing.** The condor has earned nothing over bills since 2008, so no filter could add much. The write-up says to change the position next, not the filter.
- **The source predicts stock returns, and the condor holds almost no stocks.**
- **The rule sold options in the wrong state.** The condor earned +0.4% a year over bills after a wide premium, −1.4% after a premium at or below zero, and +1.7% in the ordinary state between them.

This revision changes the position. It always holds the S&P 500, so it earns the return that the source predicts. The premium decides only whether a call is sold against the stocks. It also sells in the ordinary state, and not in the wide one.

No unit in the registry tests this rule. `covered-call-otm-when-options-dear` holds the same two tickers, but it sells the call at every premium above zero. The two rules differ only while the premium is above its median.

## The mechanism

A covered call gives up the stock's rise above the strike in return for the call's price. Whether that pays depends on two things: how dear the call is, and how far stocks rise next.

- **Premium at or below zero.** The call is priced below the volatility that stocks now have. The seller is paid too little for the risk, so the rule sells nothing.
- **Ordinary premium.** The call is priced above realised volatility, and the forecast of stock returns is modest. The seller keeps the gap, and the cap costs little.
- **Wide premium.** The call is dearest here, but the premium is usually wide after a scare. Bollerslev, Tauchen and Zhou (2009) find that stocks return most over the next quarter in this state. So the cap binds in the rebound, and it costs more than the call's price brings in.

Who loses: the buyers of calls in the ordinary state, who pay more than the volatility that follows. In the wide state, the losers are the hedgers who sell stocks or pay for protection after a scare.

The case against it is strong:

- Options are dearest when the premium is wide, so a seller gives up the best price. `covered-call-otm-when-options-dear` sells there, and beat `SPY`.
- The source's forecast is weaker with daily returns than with the five-minute returns that it uses.
- A 30-delta call costs little, so the two holdings move nearly together. Any gap will be hard to separate from luck.
- The premium is read once a quarter, and the call rolls each month.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It is the main source. Its sample ends on 2007-12-31, and it was published on 2009-02-12. Its Section 4.2.2 measures the premium as a difference of volatilities, as this rule does, with a t-statistic of 2.75 at one quarter.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

Neither tests a covered call, or a line at the median.

**Hindsight.** The choice of the ordinary state comes from the split in the drawn unit's write-up, which was made after its test on the same years. So this is a trial fitted in part to 1998 to 2026, and the source's date does not remove that. I also know from the family's write-ups that `CBOE-BXMD` had a Sharpe ratio near that of `SPY` over the full span. I have computed no return of `CBOE-BXMD` or `SPY` by the size of the premium.

## What the dependency graph says

No `CBOE-` ticker and no `SPY` has a report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `SPY`. Benchmark: `SPY` bought and held.
- Rebalance: quarterly, on daily bars, always 100% in one of the two.
- Premium: FRED's `VIXCLS`, as known then, less the standard deviation of `SPY`'s last 21 daily changes in the VIX's units.
- Condition: the premium is above zero, and at or below its median over the last 1,260 bars. When it is true, all in `CBOE-BXMD`. When it is false, all in `SPY`.
- Only `SPY`'s own bars decide. Cboe's bars start some hours earlier, and could read another day's VIX.
- Parameters: `window: 21`, `unit: 0.00062994` (1 / (100 × √252)) and `normal: 1260`, all from the drawn unit. None is tuned, and this draw will try no other value.
- The median needs five years of `SPY`, so the test starts in 1998.

## The result expected, and what refutes it

Expected: the rule holds `CBOE-BXMD` for 30% to 45% of the days. Its Sharpe ratio is 0.02 to 0.08 above that of `SPY`, with a drawdown close to that of `SPY`. A gap of that size will probably fail the check on the excess over the benchmark.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of `SPY` held.
- The Sharpe ratio is at or below that of `CBOE-BXMD` held.
- The mean of `CBOE-BXMD` less `SPY` is no higher in the quarters that the rule sells calls than in the quarters that it does not. This is the direct test of the claim.
- The mean of `CBOE-BXMD` less `SPY` is at or above zero in the quarters with a wide premium. Then the cap did not cost more than the call brought in.
