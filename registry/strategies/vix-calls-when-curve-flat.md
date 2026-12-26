# Buy VIX calls on stocks only while the VIX curve is flat

Draw `draw-1226132358`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** VIX calls on stocks are worth their price only while the VIX curve is flat.
- **Rule:** Each month, hold `CBOE-VXTH` while the VIX's share of the three-month index is above its one-year median, else `SPY`.
- **Result:** Sharpe +0.75 against SPY's +0.82 from 2009 to 2026, with a drawdown of 33% against 34%; candidate.

## The claim

Always hold the S&P 500, and add VIX calls only while they are cheap for what they cover. At the start of each month, read the VIX as a share of the three-month index. While that share is above its own one-year median, the curve is flat or inverted, and the rule holds `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise the curve is steep, and the rule holds `SPY` with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

A VIX call is priced from the VIX future, not from the VIX itself.

- **A steep curve makes the call dear.** The future then stands far above the VIX, and it falls towards the VIX as it nears expiry. The buyer of the call pays for that fall each month, even when the VIX does not move.
- **A flat curve makes it cheap.** The future stands near the VIX or below it, so the buyer pays little or nothing for the roll down.
- **The premium moves the wrong way.** By Cheng (2019), the premium in VIX futures falls or stays flat when risk rises. If so, insurance is cheapest as the danger grows.
- **Who loses.** The seller of the calls does, when it asks too little as risk rises. Cheng links the fall in the premium to a fall in the demand for hedges. In a steep curve, the loser is the hedger who buys all the time, and the rule declines to be that buyer.

**The case against the rule.**

- A flat curve often comes after the VIX has risen. The VIX tends to fall back, and the calls then expire with no value.
- A crash from a calm market starts with a steep curve, and the rule then holds no calls.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. Many months with a steep curve are such months, so there the two holdings are almost the same, and the switch can save little.
- The index buys its calls at the VIX expiry in the middle of the month. The rule switches at the start of a month, so it buys into calls about two weeks old.

## The sources

- **Cheng, I.-H. (2019).** The VIX Premium. *Review of Financial Studies* 32(1), pp. 180–227. It has no review in `docs/literature/`. This was an unattended run with no web access, so I cite its main finding from memory and have not read it for this draw. I give its year of publication and no sample end. It studies VIX futures. The step to VIX calls, to this measure of the curve and to this rule is my own.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the cost of insurance on S&P 500 volatility on average.

**Related units.** The family of `put-write-vix-curve` reads the same two indices, each day, to leave a put-writing position when the curve inverts. `put-write-with-vix-calls` holds `CBOE-VXTH` with no signal. `option-side-policy-uncertainty` chose between `CBOE-VXTH` and a covered call by the news. None chooses when to add VIX calls to stocks.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020, and that the write-up of `put-write-with-vix-calls` puts almost all the gain of `CBOE-VXTH` over `SPY` in those two years.
- I know that the VIX had risen by the end of January 2020, so the rule may well hold the calls into that crash. I have not computed the signal on any date.
- I have not computed any return of this switch before this commit.

## What the dependency graph says

`SPY` and `CBOE-VXTH` have no report in `docs/tickers/`, and the draw suggested no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** monthly, on daily bars. The harness reads the values known by the day it acts, and fills at that day's close.
- **Signal:** FRED's `VIXCLS` ÷ `VXVCLS`, read on the ticker's own bars, so that both have the same date.
- **Rule:** when the newest value is above the median of the last 252 bars, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `window: 252`, the usual year. The median splits the months in about two halves with no level to tune. This draw will try no other value.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

`VXVCLS` starts in December 2007, so the test starts about a year later, near the end of 2008. It misses October 2008.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` in 40% to 55% of months, about five switches a year, and a Sharpe ratio 0 to 0.15 above that of `SPY`. March 2020 will probably decide the sign. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.
- That last gap is no longer above zero when March 2020 is left out. Then one month, and not the curve, makes the result.

## The test

`uv run python scripts/backtest.py vix-calls-when-curve-flat`, once, on 2026-12-26 UTC. It ran on daily values from 2009-01-05 to 2026-12-24 (4,522 periods), with quoted spreads and the monthly option rolls. It is one trial, in a family of its own. I changed nothing in the rule after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.999 against the level 0.95 over one trial. That check compares the rule with bills, and the rule holds stocks all the time in a long rise. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.107 below that of `SPY` (one-sided p 0.96).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it does not qualify. The null test gives p 0.50.

The first and third columns are the harness's record. The other two are fixed books in the harness's own simulator, with the same costs. The equal shares are reset each month. All returns are net of costs and before UK tax.

| 2009 to 2026 | The rule | `CBOE-VXTH` alone | `SPY` | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +747% | +563% | +945% | +775% |
| Return a year | +12.6% | +11.1% | +14.0% | +12.8% |
| Volatility | 16.0% | 15.1% | 17.8% | 15.4% |
| Max drawdown | −33.2% | −29.9% | −33.8% | −27.2% |
| Sharpe ratio over the bills, my computation | +0.73 | +0.67 | +0.74 | +0.77 |

The last row uses one formula for all four columns: the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.75 for the rule and +0.82 for `SPY`. They also adjust for autocorrelation, and daily returns of `SPY` tend to reverse, which raises its figure more.

**Did the thesis hold? No.** Two of the four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `SPY` | **No**, +0.75 against +0.82 in the record. By my formula the gap is −0.01 (95% interval −0.35 to +0.46) |
| Sharpe ratio above that of `CBOE-VXTH` alone | Yes, a gap of +0.06 by my formula (−0.10 to +0.20) |
| `CBOE-VXTH` less `SPY` is higher on the days that the rule held the calls | Yes, by 0.25 bp a day (−4.8 to +7.2) |
| That gap stays above zero without March 2020 | **No**, −2.2 bp a day (−5.2 to +0.5) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0. So the data do not show that the signal helps, nor that it harms.

**Outside March 2020, the calls cost more while the curve was flat, not less.** This table gives the mean daily return of `CBOE-VXTH` less that of `SPY`:

| Days | Curve flat, the rule holds the calls | Curve steep, the rule holds `SPY` |
| --- | --- | --- |
| All | −1.1 bp (2,253 days) | −1.3 bp (2,269 days) |
| Without March 2020 | −3.5 bp (2,231 days) | −1.3 bp (2,269 days) |

This fits the first two risks in the case against the rule better than it fits the thesis:

- **The index already times its own calls.** It buys none when the VIX future is at or below 15. I expect many steep months to be such months, so there was less cost for the rule to avoid. I did not measure how often the index held calls.
- **A flat curve often follows a rise in the VIX.** A later fall in the VIX leaves the calls with no value. I did not test this step on its own.

**The calls paid in fast falls and not in a slow one.** Each row gives the return over the span.

| Span | The rule | `CBOE-VXTH` | `SPY` | Days with calls |
| --- | --- | --- | --- | --- |
| 19 February to 23 March 2020 | +27.6% | +27.6% | −33.8% | 100% |
| 19 February to 8 April 2025 | −10.7% | −9.5% | −18.8% | 76% |
| 22 July to 3 October 2011 | −10.1% | −10.1% | −17.9% | 100% |
| 3 January to 12 October 2022 | −30.8% | −29.3% | −24.6% | 79% |

I chose these spans after the test, from the known falls of the sample. In 2020 the rule moved to the calls at the start of February, as I had thought it might. In 2022 it held them for most of a slow fall, and lost more than `SPY`.

**One month carries the rule.** Without March 2020, the Sharpe ratio by my formula is +0.62 for the rule, +0.55 for `CBOE-VXTH` and +0.83 for `SPY`.

**After the source.** The harness splits at the end of 2019, because Cheng (2019) was published in that year. Before the split, the Sharpe ratio was +0.69 against `SPY`'s +0.94. After it, the figures are +1.05 and +0.87, with a mean excess of +0.012% a day. So the `after the source` check passes. The crash of 2020 falls just after the split, so this is the same one month again. These split figures do not subtract the bill rate.

**What I expected and what came.** The rule held the calls in 108 of 216 months, inside the 40% to 55% that I expected. It switched 91 times, about five times a year, also as expected. The Sharpe ratio came in below the range of 0 to 0.15 above `SPY`.

## What it did without

- **October 2008.** `VXVCLS` starts in December 2007, and the median needs a year of it. So the sample has one crash in which the calls paid many times their cost.
- **Measured costs of the VIX calls.** The repo holds no VIX option chain, so the roll cost and the spread of `CBOE-VXTH` are estimates (`vix-option-quotes` under `wanted`).
- **The price of the calls.** The curve stands in for how dear a call is. With option quotes, the rule could read the price itself.
- **Live history before 2011.** Cboe launched the index in 2011, and back-tested its earlier values.

## Literature issues opened

#4395, a review of Cheng (2019). Carr and Wu (2009) has its review in `docs/literature/`.
