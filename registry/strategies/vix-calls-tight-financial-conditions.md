# Buy VIX calls on stocks only while financial conditions are tight

Draw `draw-1227115148`: an explore draw for a weekly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** VIX calls on stocks are worth their price only while US financial conditions are tight.
- **Rule:** Each week, hold `CBOE-VXTH` while the NFCI is above its 52-week mean, else `SPY`.
- **Result:** Sharpe +0.63 against SPY's +0.58 from 2006 to 2026, with a drawdown of 43% against 55%; candidate.

## The claim

Always hold the S&P 500, and add VIX calls only while financial conditions are tight for their recent past. At the start of each week, read the Chicago Fed's National Financial Conditions Index (NFCI). While its newest value is above its mean of the last 52 weekly values, hold `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise hold `SPY`, with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

- **Tight conditions lengthen the bad tail, not the good one.** The NFCI is a weighted mean of about a hundred measures of risk, credit and leverage. Adrian, Boyarchenko and Giannone (2019) find that when it is tight, the lower quantiles of future growth in gross domestic product (GDP) fall, while the upper ones hardly move. A tail option pays only in the bad tail. So it should be worth most in the state that lengthens that tail.
- **Tight conditions last.** Losses make lenders cut credit, which forces sales and makes more losses. This takes weeks or months, so a weekly signal can act on it.
- **Who loses.** The seller of the calls does, if it prices them from recent volatility and not from the state of credit. In loose conditions the loser is the hedger who buys all the time, and the rule declines to be that buyer.

**The case against the rule.**

- The NFCI is public, and the VIX is one of its inputs. The price of a VIX call may hold all of its news.
- The paper is about growth in GDP over the next quarter and year. It is not about stocks, volatility or the price of an option.
- The NFCI rises after markets fall. The VIX tends to fall back after a rise, and calls bought then expire with no value.
- A crash from a calm market gives no warning. The rule then holds no calls on its first days.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. So it already leaves out some of the calm months, and the rule can save less there.
- The index buys its calls once a month. A weekly switch often buys calls that are one to three weeks old.

## The sources

- **Adrian, T., Boyarchenko, N. and Giannone, D. (2019).** Vulnerable Growth. *American Economic Review* 109(4). It has no review in `docs/literature/` yet, and issue #2988 asks for one. This was an unattended run with no web access, so I cite its main finding from memory and have not read it for this draw. I give its year of publication and no sample end. The steps to VIX calls, to the 52-week mean and to this rule are my own.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the cost of insurance on S&P 500 volatility on average.

**Related units.** `vix-calls-when-curve-flat` switches between the same two holdings each month by the VIX curve. Its thesis was refuted. This unit reads credit and funding, not the VIX curve, and rests on another source, so it starts its own family. `option-side-credit-spread` and `jobless-claims-option-side-weekly` choose between bought puts and sold calls. `hyg-financial-conditions-easing` and `commodity-etfs-financial-conditions` leave their assets for bills when the NFCI rises over 4 weeks. Both were rejected. No unit times VIX calls by the NFCI.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020. The write-up of `vix-calls-when-curve-flat` shows that March 2020 alone carried that rule.
- I know that conditions were tight from the second half of 2007 and loose in February 2020. So I expect the rule to hold the calls through 2008, and to come late to the crash of 2020. I have not computed the signal on any date.
- I have not computed any return of this switch before this commit.

## What the dependency graph says

`SPY`, `CBOE-VXTH` and `NFCI` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 name neither `CBOE-VXTH` nor `NFCI`. The thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** weekly, on daily bars.
- **Signal:** FRED's `NFCI`, as known at each decision. The Chicago Fed posts each week's value in the week after it.
- **Rule:** when the newest value is above the mean of the last 52 weekly values, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `weeks: 52`, a year of values. The mean needs no level to tune. This draw will try no other value.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

`CBOE-VXTH` starts on 2006-03-31, so the test holds both 2008 and 2020. The Chicago Fed revises the whole NFCI each week. ALFRED has no vintages of it from before 2011. So before then the rule reads revised values that no trader had.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` in 30% to 50% of weeks, and a Sharpe ratio 0 to 0.15 above that of `SPY`, mostly from 2008. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.
- That last gap is no longer above zero from 2011 on, where the NFCI's vintages exist. Then the result rests on revised values.

## The test

`uv run python scripts/backtest.py vix-calls-tight-financial-conditions`, once, on 2026-12-27 UTC. It ran on daily values from 2006-04-04 to 2026-12-24 (5,215 periods), with trading costs and the monthly option rolls. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

## The result

**Verdict: `candidate`. The thesis passes its four fixed tests, but the evidence for it is weak.** The label rests on the deflated Sharpe ratio, 0.998 against the level 0.95 over one trial. That check compares the rule with bills, and the rule always holds stocks. The checks on what the rule adds are mixed:

- **Excess after costs and tax fails:** the rule's monthly Sharpe ratio over the bills is 0.062 below that of `SPY` (one-sided p 0.86).
- **StepM passes:** it rejects zero alpha at a family-wise error rate of 10%. But the alpha after the Fama–French five factors and momentum is +2.7% a year with a standard error of 2.6%.
- **Shared pool:** it does not qualify. The null test gives p 0.30.

The first and third columns are the harness's record. The other two are fixed books in the harness's own simulator, with the same costs. The equal shares are reset each month. All returns are net of costs and before UK tax.

| 2006 to 2026 | The rule | `CBOE-VXTH` alone | `SPY` | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +808% | +549% | +686% | +656% |
| Return a year | +11.2% | +9.5% | +10.5% | +10.3% |
| Volatility | 17.6% | 16.4% | 19.3% | 16.8% |
| Max drawdown | −43.3% | −43.3% | −55.4% | −49.4% |
| Sharpe ratio over the bills, my computation | +0.59 | +0.53 | +0.52 | +0.56 |

The last row uses one formula for all four columns: the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.63 for the rule and +0.58 for `SPY`.

**The four tests fixed in the thesis:**

| Test | Result |
| --- | --- |
| Sharpe ratio above that of `SPY` | Yes, +0.63 against +0.58 in the record. By my formula the gap is +0.07 (95% interval −0.14 to +0.28) |
| Sharpe ratio above that of `CBOE-VXTH` alone | Yes, a gap of +0.07 by my formula (−0.18 to +0.27) |
| `CBOE-VXTH` less `SPY` is higher on the days that the rule held the calls | Yes, by 1.7 bp a day (−1.6 to +5.9) |
| That gap stays above zero from June 2011 on, with real vintages | Yes, by 0.4 bp a day (−2.4 to +4.2) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0. So the signs agree with the thesis, and the data do not show that the signal helps.

**Random timing does as well about one time in five.** I moved the rule's own sequence of choices to 4,000 random starting dates, before the cost of the switches. The rule's Sharpe ratio is at percentile 81 of these.

**The gain comes from 2008 and March 2020.** I looked at the next two splits after the result, so they are not fixed tests. I left March 2020 out of the thesis's tests, although I knew that it had carried `vix-calls-when-curve-flat`. That made the fourth test too easy to pass.

| Days | `CBOE-VXTH` less `SPY`, calls held | The same, other days | Sharpe ratio, the rule | Sharpe ratio, `SPY` |
| --- | --- | --- | --- | --- |
| All | +0.5 bp | −1.2 bp | +0.59 | +0.52 |
| To May 2011, on revised values | +4.3 bp | −0.5 bp | +0.36 | +0.14 |
| From June 2011, on real vintages | −1.0 bp | −1.4 bp | +0.71 | +0.71 |
| All, without March 2020 | −1.1 bp | −2.0 bp | +0.57 | +0.57 |
| From June 2011, without March 2020 | −3.2 bp | −2.4 bp | +0.69 | +0.81 |

- **On real vintages, the rule only equals `SPY`.** All of its gain in Sharpe ratio is in the span where it read values that no trader had.
- **Without March 2020, that span goes against the thesis.** The calls cost more on the days that the rule held them than on the other days. The rule's Sharpe ratio is 0.12 below that of `SPY`, with an interval of −0.22 to −0.04.

**The calls paid in 2008 and hurt in a slow fall.** I chose these spans after the test, from the known falls of the sample. Each row gives the return over the span.

| Span | The rule | `CBOE-VXTH` | `SPY` | Days with calls |
| --- | --- | --- | --- | --- |
| 10 October 2007 to 9 March 2009 | −43.3% | −43.3% | −55.4% | 100% |
| 25 July to 3 October 2011 | −20.6% | −10.1% | −18.0% | 88% |
| 20 February to 23 March 2020 | −10.1% | +27.6% | −33.8% | 43% |
| 4 January to 12 October 2022 | −29.3% | −29.3% | −24.6% | 100% |
| 20 February to 8 April 2025 | −18.6% | −9.5% | −18.8% | 15% |

- **2008 went as the mechanism says.** Conditions were tight before the crash and stayed tight, so the rule held the calls through it.
- **Fast falls came with little warning.** In 2020 the first return with calls is that of 10 March, after much of the fall. The calls still paid in the days after it. In 2011 the rule came late, and lost more than either holding.
- **2022 was a slow fall.** Conditions were tight all year, and the calls only cost money.

**After the source.** The harness splits at the end of 2019, because Adrian, Boyarchenko and Giannone (2019) was published in that year. Before the split, the Sharpe ratio was +0.62 against `SPY`'s +0.58. After it, the figures are +0.94 and +0.87, with a mean excess of +0.006% a day. So the `after the source` check passes. March 2020 falls just after the split. These split figures do not subtract the bill rate. The paper says nothing about options, so this does not test its own finding.

**What I expected and what came.** The rule held the calls on 36% of the days, inside the 30% to 50% that I expected. It switched 71 times, about three times a year. The gain in the Sharpe ratio is inside the range of 0 to 0.15 and comes mostly from 2008. The check of the excess over `SPY` fails, also as expected.

## What it did without

- **First-release values before 2011.** ALFRED's first vintage of the NFCI is of 2011-05-26. So the rule's best span, 2008, rests on values that were estimated later.
- **Measured costs of the VIX calls.** The repo holds no VIX option chain, so the roll cost and the spread of `CBOE-VXTH` are estimates (`vix-option-quotes` under `wanted`).
- **Live history before 2011.** Cboe launched the index in 2011, and back-tested its earlier values.
- **The source itself.** I cited its finding from memory.

## Literature issues opened

None. Issue #2988 already asks for a review of Adrian, Boyarchenko and Giannone (2019). Carr and Wu (2009) has its review in `docs/literature/`.
