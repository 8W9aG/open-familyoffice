# Buy VIX calls on stocks only while the VIX itself is steady

Draw `draw-1228143445`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** VIX calls on stocks are worth their price only while the VIX itself has moved little.
- **Rule:** Each day, hold `CBOE-VXTH` while the VIX's 63-day volatility is at or below its one-year median, else `SPY`.
- **Result:** Sharpe +0.49 against SPY's +0.58 from 2006 to 2026, with a drawdown of 56% against 55%; candidate.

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

## The test

`uv run python scripts/backtest.py vix-calls-when-vix-is-steady`, once, on 2026-12-28 UTC. It ran on daily values from 2006-04-04 to 2026-12-24 (5,215 periods), with trading costs and the monthly option rolls. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.987 against the level 0.95 over one trial. That check compares the rule with bills, and the rule always holds stocks. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.101 below that of `SPY` (one-sided p above 0.99).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%. The alpha after the Fama–French five factors and momentum is −1.9% a year, with a standard error of 1.0%.
- **Maximum drawdown:** 55.9%, over the cap of 50%.
- **Shared pool:** it does not qualify. The null test gives p 0.69.

The first and third columns are the harness's record. The other two are fixed books in the harness's own simulator, with the same costs. The equal shares are reset each month. All returns are net of costs and before UK tax.

| 2006 to 2026 | The rule | `CBOE-VXTH` alone | `SPY` | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +459% | +549% | +686% | +656% |
| Return a year | +8.7% | +9.4% | +10.5% | +10.3% |
| Volatility | 18.6% | 16.4% | 19.3% | 16.8% |
| Max drawdown | −55.9% | −43.3% | −55.4% | −49.3% |
| Sharpe ratio over the bills, my computation | +0.45 | +0.53 | +0.52 | +0.56 |

The last row uses one formula for all four columns: the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.49 for the rule and +0.58 for `SPY`. The rule earned less than either of its two holdings.

**The four tests fixed in the thesis:**

| Test | Result |
| --- | --- |
| Sharpe ratio above that of `SPY` | **No**, +0.49 against +0.58 in the record. By my formula the gap is −0.08 (95% interval −0.18 to +0.05) |
| Sharpe ratio above that of `CBOE-VXTH` alone | **No**, a gap of −0.08 by my formula (−0.46 to +0.27) |
| `CBOE-VXTH` less `SPY` is higher on the days that the rule held the calls | **No**, it is lower by 1.4 bp a day (−7.1 to +3.4) |
| That gap is above zero without March 2020 | Yes, +0.6 bp a day (−2.8 to +4.3) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0. So the data do not show that the signal harms, but nothing in them supports it.

**Random timing does better about seven times in ten.** I moved the rule's own sequence of choices to 4,000 random starting dates, before the cost of the switches. The rule's Sharpe ratio is at percentile 28 of these.

**The rule sold the calls just before they paid.** This table gives the mean daily return of `CBOE-VXTH` less that of `SPY`. I added the split at autumn 2008 after the test.

| Days | Calls held | Other days | Sharpe ratio, the rule | Sharpe ratio, `SPY` |
| --- | --- | --- | --- | --- |
| All | −1.3 bp | +0.1 bp | +0.45 | +0.52 |
| Without March 2020 | −1.3 bp | −1.9 bp | +0.50 | +0.57 |
| Without September to November 2008 | −1.6 bp | −0.8 bp | +0.56 | +0.66 |
| Without both | −1.6 bp | −2.8 bp | +0.63 | +0.72 |

Outside the two crashes the calls did cost a little less in a steady quarter, as the thesis says. The gap is 1.2 bp a day, with an interval of −1.7 to +4.9. But they still cost money in both states, so the rule trails `SPY` there too.

Each row below gives the return over a span. I chose the spans after the test, from the known falls of the sample.

| Span | The rule | `CBOE-VXTH` | `SPY` | Days with calls |
| --- | --- | --- | --- | --- |
| 10 October 2007 to 9 March 2009 | −55.9% | −43.3% | −55.4% | 50% |
| 2 September to 20 November 2008 | −37.3% | −18.8% | −41.1% | 24% |
| 25 July to 3 October 2011 | −18.0% | −10.1% | −18.0% | 0% |
| 20 February to 23 March 2020 | −31.0% | +27.6% | −33.8% | 22% |
| 4 January to 12 October 2022 | −24.4% | −29.3% | −24.6% | 55% |
| 20 February to 8 April 2025 | −8.6% | −9.5% | −18.8% | 35% |

- **March 2020 went against my guess.** The rule did hold the calls into the fall, as I expected. But the first days of the fall made the VIX jump, so its 63-day volatility passed the median. The rule sold the calls at the end of February, and they paid most in March.
- **This is a fault of the design, not bad luck.** The signal reads the jump that the calls are there to pay for. So it leaves them early in every large shock.
- **2025 was a short fall with one sharp week.** There the rule lost less than half of what `SPY` lost.

**After the source.** The harness splits at the end of 2019, because the paper was published in that year. Before the split, the Sharpe ratio was +0.44 against `SPY`'s +0.58. After it, the figures are +0.89 and +0.87, with a mean excess of just below zero. So the `after the source` check fails. These split figures do not subtract the bill rate.

**What I expected and what came.** The rule held the calls on 48% of the days and switched 129 times, about six times a year. Both are inside what I expected. The Sharpe ratio came in below my range, which ended at 0.05 below `SPY`.

**What a revision could change.** A rule could keep its calls to their expiry after it buys them, so that a jump does not sell them. That idea comes from these results, so it would be a second trial in this family. This draw does not test it.

## What it did without

- **The price of the calls.** The repo holds no VIX option chain. So the rule reads how much the VIX moved, and not the volatility that the calls imply. The paper is about the second (`vix-option-quotes` under `wanted`).
- **Measured costs of the VIX calls.** The roll cost and the spread of `CBOE-VXTH` are estimates.
- **Live history before 2011.** Cboe launched the index in 2011, and back-tested its earlier values. That includes 2008.

## Literature issues opened

#4763, a review of Huang, Schlag, Shaliastovich and Thimme (2019). Carr and Wu (2009) has its review in `docs/literature/`.
