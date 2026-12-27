# Buy puts only in a confirmed downtrend, else sell calls

Draw `draw-1227124347`: a revise draw for a quarterly strategy in the options market. It revises `sell-calls-uptrend-buy-puts-downtrend`, and it is the second trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** Puts on stocks are worth their price only when the yearly and the quarterly trend are both down.
- **Rule:** Each quarter, hold `CBOE-PPUT` when `SPY` fell over both 252 and 63 days, and `CBOE-BXMD` otherwise.
- **Result:** Sharpe +0.59 against CBOE-BXMD's +0.58 from 1994 to 2026, with a drawdown of 38% against 47%; candidate.

## The claim

At the start of each quarter, look at the change in `SPY`'s price over the last 252 trading days and over the last 63. When both are down, hold `CBOE-PPUT`: the S&P 500 with a one-month 95% put bought each month. Otherwise hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold each month. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, with a smaller maximum drawdown.

## What failed in the parent

The parent bought puts after any fall over 252 days. Its write-up gives these failures:

- **The switch added nothing.** Its Sharpe ratio was +0.571, against +0.574 for `CBOE-BXMD` alone. In the 29 quarters in puts, the mean gap to `CBOE-BXMD` was −0.5 percentage points a quarter.
- **The signal was late out.** It held puts through the rebound of 2009 and lost half of it.
- **The falls came in steps.** A one-month 95% put doesn't cover the first 5% of a month's fall, so slow falls cost the premium and paid nothing.
- **It missed the fast crash of 2020,** when the yearly trend was still up.

This revision addresses the second failure, and through it the first. It can't repair the third in the quarters that it still holds puts. It doesn't address the fourth: a rule that also bought puts after a short fall alone would buy them after each correction, which is a different claim.

The benchmark also changes, from `SPY` to `CBOE-BXMD`. The parent's gain over `SPY` was the gain of selling calls all the time. The open question is whether the puts add to that.

## The mechanism

- **In a rise, or a rebound, sell insurance.** Buyers of index options pay on average more than the options turn out to be worth. After a fall that has stopped, implied volatility is still high, so the call sold is dear.
- **In a fall that goes on, own insurance.** The covered call keeps nearly all of a further fall. The put bounds each month's loss near 5% plus its premium.
- **Why two horizons.** A yearly change stays negative for months after the low. The change over the last quarter turns sooner. When the two disagree, the fall may be over, and a put bought then pays its dearest premium for a risk that is fading.
- **Who is on the other side.** Investors who react slowly to bad news make a fall persist, and the put's seller then charges too little. Investors who want upside or protection at any price pay the call's seller.

Against it: a sharp fall in one quarter often reverses in the next, so the confirmation can pick the lows. A rebound from a deep fall is also when a sold call costs its seller most. And fewer quarters in puts give less evidence.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2). Its review is `docs/literature/time-series-momentum.md`. It reports that returns persist over horizons of 1 to 12 months in 58 futures. Its sample ends in 2009, and it was published in 2012. It holds for a month, and this rule for a quarter.
- Against it, Huang et al. (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, dispute the evidence.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`.

None of them tests this rule. The need for both horizons to agree is this draw's own step.

**Hindsight.** This change was chosen after reading the parent's result, which names the rebound of 2009 as a loss. So a gain in 2009 is not evidence. I also know that stocks fell for most of 2000 to 2002, 2008 and 2022. No span is fully out of sample, and the span after 2009 is the fairer one.

## What the dependency graph says

`SPY`, `CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `SPY`. Benchmark: `CBOE-BXMD` bought and held.
- Rebalance: quarterly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: all in `CBOE-PPUT` when `return(ticker(SPY), slow) <= 0` and `return(ticker(SPY), fast) <= 0`. Otherwise all in `CBOE-BXMD`.
- Parameters: `slow: 252`, the parent's value. `fast: 63`, one quarter, the same length as the hold. `zero: 0`. `one: 1` tells the two tickers apart in the grammar. None is tuned, and this draw will try no other value.
- Costs: the registry's roll cost and spread of each index. Both come from quotes since 2008, so they are too low for the years before.

## The result expected, and what refutes it

Expected: the rule holds puts in 12 to 20 quarters, against the parent's 29. Its Sharpe ratio is above `CBOE-BXMD`'s by a few hundredths, which 33 years can't separate from zero.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held.
- The maximum drawdown is not smaller than `CBOE-BXMD`'s.
- In the quarters that it holds `CBOE-PPUT`, that index returned no more than `CBOE-BXMD` on average.
- In the quarters where only the yearly change is down, which this rule moves from puts to calls, `CBOE-BXMD` returned no more than `CBOE-PPUT` on average.

## The result

The test: `scripts/backtest.py buy-puts-only-in-confirmed-downtrend --family`, on Cboe's daily index values and Yahoo Finance's daily `SPY` bars, from 1994-04-05 to 2026-12-24 (8,233 periods). The run charges each index's roll and spread. It is the second trial in the family. The parent's record was run again to count both trials, and its verdict stays candidate.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over two trials. That tests the return against bills, and any book that holds stocks for 33 years has a good chance to pass it. The checks against the benchmark fail. After costs and tax, the monthly Sharpe ratio over the bills is 0.032 below `CBOE-BXMD`'s (one-sided p 0.84). StepM does not reject zero alpha at a 10% family-wise error rate.

After costs and before UK tax, on the same days:

| Metric | This rule | `CBOE-BXMD` alone | The parent |
| --- | --- | --- | --- |
| Total | +2,021.7% | +2,105.4% | +1,882.4% |
| A year | +9.8% | +9.9% | +9.6% |
| Volatility | 15.1% | 15.9% | 15.1% |
| Sharpe ratio | +0.587 | +0.575 | +0.572 |
| Max drawdown | −37.7% | −47.1% | −37.6% |

**Did the thesis hold? No.** One of its four refutations came true, and it is the one that tests the puts:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `CBOE-BXMD`'s | Yes, +0.587 against +0.575. The gap is not separated from zero |
| Maximum drawdown smaller than `CBOE-BXMD`'s | Yes, 37.7% against 47.1% |
| In the quarters in puts, `CBOE-PPUT` returned more than `CBOE-BXMD` | **No**, a mean of +2.2% a quarter against +2.5% |
| In the quarters moved from puts to calls, `CBOE-BXMD` returned more than `CBOE-PPUT` | Yes, +3.0% against +2.2%, in 10 quarters |

The means are of the index values, before the harness's costs.

**The puts still paid in one quarter.** The rule held `CBOE-PPUT` in 19 of 131 quarters, 15% of the days, and switched 21 times. `CBOE-PPUT` beat `CBOE-BXMD` in 8 of the 19. The mean gap was −0.3 percentage points a quarter, with a standard error of 1.5. In the last quarter of 2008, `CBOE-PPUT` gained 2.8% while `CBOE-BXMD` lost 18.8%. Without that quarter, the mean gap is −1.5 points. So the second horizon did not find the quarters where a put is worth its price.

**What the second horizon changed.** It moved 10 quarters from puts to calls. `CBOE-BXMD` did better in 6 of them. The mean gain was 0.8 points a quarter, with a standard error of 1.4.

- **2009.** From 2009-03-10 to the end of the year, the rule gained 43.9%, the parent 36.8% and `CBOE-BXMD` 67.1%. The repair was partial. At the start of April 2009 both trends were still down, so the rule bought puts again, and `CBOE-BXMD` beat them by 6.3 points in that quarter.
- **2001.** In the quarter that started in July 2001, the 63-day change was up and the rule sold calls. It lost 14.8%, and the parent lost 5.3%. That was the largest cost of the change.
- **2020.** From 2020-02-20 to 2020-03-23 the rule lost 32.3%, as `CBOE-BXMD` did. The thesis said that it can't repair this.

By span, the Sharpe ratio over the bills, with no adjustment for autocorrelation:

| Span | This rule | `CBOE-BXMD` | The parent |
| --- | --- | --- | --- |
| To the end of 2009 | +0.43 | +0.43 | +0.41 |
| 2010 to 2019 | +0.75 | +0.75 | +0.75 |
| From 2020 | +0.50 | +0.48 | +0.48 |

A circular block bootstrap, with blocks of 21 days, puts the gap to `CBOE-BXMD` between −0.09 and +0.16 at 95%. It puts the gap to the parent between −0.06 and +0.06. So the record separates none of the three.

**After the source.** Over the 4,268 periods after the end of 2009, the Sharpe ratio was +0.84 against `CBOE-BXMD`'s +0.84, by the harness's split, which does not subtract the bills. The mean excess was +0.001% a period. The rule held puts in only 5 quarters of that span, so it says little.

**What I expected and what came.** The count of quarters in puts (19) and the small gain in the Sharpe ratio were as expected. I expected the puts to beat the calls in the quarters that were left, and they did not. Two trials have now failed on the same point. The gain that both show is a smaller loss in 2008, and it is not evidence that a trend tells when to buy a put.

## What it did without

- **A fresh `SPY` close.** On the bars of a Cboe index, the harness reads `SPY` one day late (#4289). So each decision used the close two sessions before the fill, and not one. This is no look-ahead. With the newer close, the parent's signal differs in 3 of the 131 quarters, and this rule's in 3.
- **Costs before 2008.** The registry's roll costs come from quotes of 2008 to 2026. Spreads were wider before, and 14 of the 19 quarters in puts are from before 2010. The `wanted` entry would measure them.
- **Live index values for the early years.** Cboe back-tested the values from before each index's launch.

## Literature issues opened

None. Each source has a review in `docs/literature/`. No new source was read: this was an unattended run.
