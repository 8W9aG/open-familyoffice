# Hold stocks after a wide variance premium, the iron condor after an ordinary one, and bills after none

Draw `draw-1231184910`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the tenth trial of the `cboe-cndr-variance-premium` family.

## In brief

- **Claim:** A wide variance premium favours stocks, and an ordinary one favours selling an iron condor.
- **Rule:** Each quarter, hold SPY after a wide premium, the copied iron condor after an ordinary one, and bills after none.
- **Result:** Sharpe +0.35 against +0.39 for the two in equal shares from 1998 to 2026, with a drawdown of 41% against 32%; rejected.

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

## The test

`uv run python scripts/backtest.py stocks-or-condor-by-premium`, on 2026-12-31 (UTC). It ran on daily bars from 1998-04-02 to 2026-12-30 (7,231 periods, 345 months), with the spreads and the monthly roll cost. It ran the rule once, and no parameter changed after the thesis. It is the tenth trial of its family, so the nine other members ran again too.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.477 over 10 trials, below the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and tax, the monthly Sharpe ratio over bills is 0.080 below that of the benchmark (one-sided p = 0.95).

The table is from the record, except its last column, which is my own sum from the stored prices. It is net of costs and before UK tax, and the dividends of `SPY` are net of the tax withheld at source.

| 1998 to 2026 | The rule | The two in equal shares | SPY held |
| --- | --- | --- | --- |
| Total | +374% | +391% | +903% |
| Return a year | +5.6% | +5.7% | +8.4% |
| Volatility | 13.5% | 11.5% | 19.4% |
| Sharpe ratio | +0.35 | +0.39 | |
| Sharpe ratio, no adjustment for autocorrelation | +0.31 | +0.35 | +0.40 |
| Max drawdown | −41.2% | −31.7% | −55.4% |

- **Exposure:** it held `SPY` for 45% of the days, the condor for 35%, both in equal shares for 3%, and bills for 17%.
- **Factors:** the beta to the market is 0.47. The alpha after the Fama–French five factors and momentum is −0.5% a year (standard error 1.7%).
- **Shared pool:** it doesn't qualify.

**Did the thesis hold?** No. Two of its four refutations came true.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above the two in equal shares | No, +0.35 against +0.39. The 95% interval of the gap is −0.28 to +0.20 |
| Sharpe ratio above that of `SPY` | No, +0.31 against +0.40. The 95% interval of the gap is −0.33 to +0.15 |
| `SPY` returned more over bills after a wide premium than in the other quarters | Yes, +2.0% a quarter against +1.2%. The gap is 0.8 points with a standard error of 1.6, so it shows nothing |
| Above the median of random holdings | Yes, the 91st percentile (p = 0.09) |

The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws, on the ratios with no adjustment.

**The premium barely sorted the quarters.** I rebuilt the premium at the start of each quarter, on the clock of `SPY`. Returns are over bills, a quarter, with standard errors in brackets.

| Premium at the quarter's start | Quarters | `SPY` | `CBOE-CNDR` |
| --- | --- | --- | --- |
| Wide | 54 | +2.0% (1.1) | +0.4% (0.5) |
| Ordinary | 41 | +0.9% (1.1) | +0.4% (0.5) |
| None | 20 | +1.8% (2.7) | −1.3% (0.8) |

- **Stocks did almost as well with no premium as with a wide one.** The source's fitted line gives a negative return there. The rule sat in bills in the second quarter of 2020, when `SPY` beat bills by 25.7%, in the second of 2009 (13.9%) and in the first of 2019 (12.8%). Realised volatility is highest just after a crash, so the premium is lowest when a rebound may start.
- **The condor was a poor place to wait.** In the ordinary state it earned half of what `SPY` did. That state was chosen with hindsight, and it still did not help.
- **The worst quarters came after a wide premium.** `SPY` lost to bills by 20.5% in the first quarter of 2020, by 16.4% in the third of 2001 and by 14.5% in the fourth of 2018. The thesis named this risk.

**The two tickers did not read the same premium.** The thesis expected this near a line, and it mattered more than I thought. Cboe's bars start before those of `SPY`, so the condor's half of the rule reads the premium about one day late. The delay changed the holding in 11 of the 115 quarters:

- In four they left the rule in bills while the premium was positive: the first of 2012, the fourth of 2015, and the first quarters of 2022 and 2023.
- In four they held the condor while the premium was at or below zero on the later reading: the fourth of 2008, the third of 2012, the second of 2023 and the third of 2026.
- In three they held both: the third of 2005, the second of 2013 and the second of 2016.

With one clock, my approximate rebuild gives a Sharpe ratio of +0.40, with no adjustment and no switching costs. That equals `SPY` held, at +0.40, and is above the two in equal shares, at +0.35. I computed this after the test, so it is not a result and I did not run it as a trial. It does show how fragile the rule is: a delay of one day in a signal that is read once a quarter moves the Sharpe ratio by 0.09.

**By span**, the Sharpe ratios over bills, with no adjustment, are:

| Span | The rule | The two in equal shares | SPY held | CBOE-CNDR held |
| --- | --- | --- | --- | --- |
| April 1998 to 2007 | +0.20 | +0.26 | +0.13 | +0.50 |
| 2008 and 2009 | −0.28 | −0.13 | −0.18 | +0.30 |
| 2010 to 2019 | +0.69 | +0.59 | +0.87 | −0.23 |
| 2020 to 2026 | +0.30 | +0.45 | +0.60 | −0.20 |

**After the source.** The edge did not hold. After 2007-12-31, the harness gives a Sharpe ratio of +0.53 against +0.58 for the benchmark. The harness's check passes, because the mean excess is +0.002% a period. Those ratios don't subtract bills.

**What the revision fixed, and what it did not.** The return rose from +2.1% a year for the drawn unit to +5.6%. That comes from holding stocks for part of the time, and stocks held all of the time gave more, for each unit of risk too.

**What comes next.** Ten trials have now read this premium from the VIX and daily closes, and none passed. In this test, neither stocks nor the condor paid clearly more in one state than in another. I would not try an eleventh on the same daily signal. If a later rule compares a Cboe index with `SPY`, only one ticker's bars should decide, as in `sell-calls-ordinary-premium`.

## What it had to do without

- **Realised variance from five-minute returns,** which the source uses. This rule uses daily closes.
- **Costs before 2008.** The condor's roll cost is a mean of quotes from 2008 to 2026, so it is probably too low for the early years.
- **Live index values before 2015.** Cboe back-tested the earlier ones.

The family's root unit, `cboe-cndr-variance-premium`, lists the paid datasets that would fill the first two gaps. So this spec lists none again.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. This was an unattended run, and it read no new source.
