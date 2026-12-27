# Buy puts only in a confirmed downtrend, else sell calls

Draw `draw-1227124347`: a revise draw for a quarterly strategy in the options market. It revises `sell-calls-uptrend-buy-puts-downtrend`, and it is the second trial in that family. This thesis is committed before any test.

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
