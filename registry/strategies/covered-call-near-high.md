# Sell the call near the high, and hold the stocks alone after a fall

Draw `draw-1225140020`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** Selling calls pays near the market's high, and holding stocks alone pays after a fall.
- **Rule:** Each day, hold `CBOE-BXM` while `SPY` is within 10% of its one-year high, and `SPY` otherwise.
- **Result:** Sharpe +0.39 against +0.48 for the two in equal shares from 2002 to 2026, with a drawdown of 51% against 48%; candidate.

## The claim

Always hold the S&P 500. Sell a one-month at-the-money call on it only while the index is within 10% of its one-year high. After a deeper fall, hold the stocks with no call sold. This earns a higher net Sharpe ratio than the covered call and the stocks held in equal shares.

## The mechanism

- **A covered call sells the rebound.** `CBOE-BXM` sells a new call at the money each month. After a fall, the new strike is near the low. The book then takes nearly all of a further fall, and the call caps the rise that follows.
- **Large rises come after large falls.** Volatility comes in clusters, so months with a rise larger than the call's price are more common after a fall. Near a high, volatility is low and most monthly rises are small. The call's price then covers more of what the seller gives up.
- **Who is on the other side.** Near the high, it is the investor who buys index calls for a further rise and pays more than the volatility that follows. After a fall, the investor who wants income still sells calls, and gives the rebound to their buyer.

Against it:

- **The price of the call rises too.** The VIX is high after a fall, so the seller collects more. If the market prices the rebound correctly, the rule gives up the largest premiums.
- **A fall of 10% isn't always the low.** In a long bear market, the rule holds stocks with no premium while they continue to fall.
- **Calls sold in a calm market are cheap.** Stocks rise most of the time near a high, and the call then costs the book a part of the equity premium.
- **The stock exposure differs.** `SPY` has a beta of 1 and the covered call about 0.62 (Israelov and Nielsen). So the rule also holds more stocks after a fall. A gain can come from that and not from the option.
- **The switch isn't at the roll.** The rule can enter `CBOE-BXM` on any day, and then it holds a call sold up to a month before.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It splits the covered call into passive equity, short volatility and equity timing. The timing part has 26% of the risk and a return with a t-statistic of 0.4. The paper doesn't test a gate on the drawdown. That step is mine.

**Hindsight.** I read the write-up of `covered-call-speculators-short` before this thesis. It shows that the sold call capped the rebound of 2020, and that `CBOE-BXM` trailed `SPY` by about four points a year from 2002 to 2026. I also read the summaries of the registry's other option strategies. I know when the large falls of the sample were. So the idea isn't independent of the sample. I have computed no return on this rule and no value of its signal.

`sell-calls-uptrend-buy-puts-downtrend` is the nearest unit. It reads the 12-month change each quarter, and buys puts after a fall. This rule reads the distance from the high each day, and buys no option after a fall.

## What the dependency graph says

`CBOE-BXM` and `SPY` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: `SPY`'s last close over its highest close of the last 252 trading days, with dividends excluded.
- Condition: when the signal is 0.90 or more, all in `CBOE-BXM`. Otherwise, all in `SPY`.
- Parameters: `year: 252`, one year of trading days. `floor: 0.9`, because a fall of 10% is the usual name for a correction. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Timing: the rule acts on day d, reads the closes up to d − 1, and fills at the close of d.
- Costs: the registry's spread of each ticker and the roll cost of `CBOE-BXM`.
- Sample: from 2002, when `CBOE-BXM` starts.

## The result expected, and what refutes it

Expected: the call sold on 75% to 85% of days, and two to five switches a year. I expect a Sharpe ratio within 0.05 of that of the equal shares. The label may be `candidate` even if the thesis fails, because both tickers hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- `CBOE-BXM` less 0.62 times `SPY`, each over bills, returned no more on average on the days near the high than on the days after a fall. This removes the stock exposure from the comparison.
- The rule's mean return is at or below the median of its own choices moved to random dates.

## The test

`uv run python scripts/backtest.py covered-call-near-high`, on 2026-12-25. It ran on daily bars from 2002-03-26 to 2026-12-24 (6,229 periods), with each ticker's spread and the roll cost of `CBOE-BXM`. It is one rule with one set of parameters.

**I ran it twice, and corrected the spec between the runs.** The first spec read `SPY` with `ticker(SPY)`. On the bars of a Cboe index, that gives `SPY`'s close of the day before (#4289). So the two tickers read the gate one day apart, and on 50 days the book held neither. That broke the first line of the claim, which always holds the S&P 500. The spec now reads `series(yahoo-finance.SPY, Close)`, and the book is fully invested on each day. No parameter changed. The first run had a Sharpe ratio of 0.38 and the label `candidate`. The record is the second run, and both runs refute the thesis. The deflated Sharpe ratio counts them as one trial.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.975 against the level of 0.95 over one trial. That check asks only whether the rule beats bills, and any mix of these two holds stocks. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.068 below the benchmark's (one-sided p = 0.998).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Shared pool:** it does not qualify. The null test gives p = 0.56.

The drawdown check passes only because the harness reads it at 0.95 times the exposure. The raw drawdown is over the cap of 50%.

These returns are net of costs and before UK tax:

| 2002 to 2026 | The rule | The two in equal shares, reset daily |
| --- | --- | --- |
| Total | +367% | +510% |
| Return a year | +6.4% | +7.6% |
| Volatility | 16.8% | 16.0% |
| Sharpe ratio | +0.39 | +0.48 |
| Max drawdown | −51.3% | −48.0% |

The rule's alpha after the Fama–French five factors and momentum is −2.4% a year (standard error 1.0%).

**Did the thesis hold? No.** One of the three refutations came true, and one is enough. The other two show no skill either:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of the two in equal shares | **No**, +0.39 against +0.48 |
| `CBOE-BXM` less 0.62 × `SPY` returned more near the high | Yes, by 0.6 points a year, with a 95% interval from −6.7 to +7.7 |
| Mean return above the median of its own choices at random dates | Yes, at percentile 65, but its Sharpe ratio is at percentile 22 |

The figures from here on are my own computations. I rebuilt the choices from `SPY`'s closes, and took the returns of the two tickers before costs. The rebuilt daily returns have a correlation of 0.99998 with the record's. The intervals and standard errors come from a circular block bootstrap in blocks of 63 days, with 4,000 draws. The random dates are 2,000 circular shifts of the rule's own sequence.

**The sold call earned nothing in either state.** The rule sold the call on 80% of the days:

| State | Days | `SPY` over bills, a year | `CBOE-BXM` over bills, a year | `CBOE-BXM` less 0.62 × `SPY`, a year | `SPY`'s volatility |
| --- | --- | --- | --- | --- | --- |
| Within 10% of the high | 4,982 | +8.9% | +4.9% | −0.6% (standard error 0.9) | 13.5% |
| After a deeper fall | 1,247 | +11.3% | +5.8% | −1.2% (standard error 3.6) | 32.7% |

The mechanism says that the call's price covers the lost rises near a high. It didn't. The covered call earned 4.0 points a year less than `SPY` there. Its smaller stock exposure explains 3.4 of them, and the sold option lost the other 0.6.

**The gate put the most stock risk in the wildest days.** `SPY`'s volatility was 32.7% on the days after a fall, against 13.5% near the high. The rule held a beta of 1 on the first and about 0.6 on the second. `SPY` did earn more after a fall, but not enough for that risk. This is why the mean return is above the median of the random dates and the Sharpe ratio is far below it.

**It did catch the rebounds, and paid for them in the falls.** I chose these spans after the test. The rule and the equal shares are after costs, and the two tickers are before costs:

| Span | The rule | Equal shares | `CBOE-BXM` | `SPY` |
| --- | --- | --- | --- | --- |
| 2007-10-10 to 2009-03-09 | −50.5% | −48.0% | −39.1% | −55.2% |
| 2009-03-10 to 2010-04-23 | +74.0% | +66.4% | +52.3% | +83.7% |
| 2020-02-20 to 2020-03-23 | −32.5% | −32.0% | −30.2% | −33.7% |
| 2020-03-24 to 2020-08-31 | +49.9% | +41.3% | +26.8% | +57.4% |
| 2022-01-04 to 2022-10-12 | −15.4% | −21.0% | −17.2% | −24.5% |
| 2022-10-13 to 2023-07-31 | +22.4% | +24.5% | +19.6% | +30.0% |

In 2008, the rule left the call early in the fall and took most of the loss of stocks alone. That is the second risk that the thesis named.

**By span,** as Sharpe ratios over bills, by one formula with no adjustment for autocorrelation:

| Span | Days with the call sold | The rule | Equal shares | `CBOE-BXM` | `SPY` |
| --- | --- | --- | --- | --- | --- |
| March 2002 to 2009 | 63% | +0.05 | +0.09 | +0.16 | +0.08 |
| 2010 to 2019 | 93% | +0.65 | +0.76 | +0.64 | +0.89 |
| From 2020 | 81% | +0.51 | +0.51 | +0.37 | +0.62 |
| All | 80% | +0.35 | +0.43 | +0.37 | +0.50 |

- **After the source.** After Israelov and Nielsen's sample ends in 2014, the harness gives +0.82 against +0.84, on a basis that doesn't subtract bills. The mean excess is −0.001% a period, so the `after the source` warning fires. The paper doesn't test this gate.
- **What I expected and what came.** I expected the call sold on 75% to 85% of days, and it was 80%. I expected two to five switches a year, and there were 99 in all, four a year. I expected a Sharpe ratio within 0.05 of that of the equal shares, and it was 0.09 below.

## What it did without

- **A switch at the roll.** `CBOE-BXM` sells its call on the third Friday, and the gate can turn on any day. So the rule often entered a call sold up to a month before, at another strike.
- **Equal stock exposure.** The rule moves between a beta of about 0.6 and 1. A hedge would test the option alone, but it needs a daily delta that the registry doesn't hold for this index.
- **Costs before 2008.** The roll cost comes from quotes of 2008 to 2026. Spreads were probably wider before.
- **Many large falls.** Only 20% of the days are after a fall of 10%, in a few long blocks. The intervals are wide for this reason.

I list no dataset under `wanted`. The rule trails the equal shares before the choice of data matters.

## Literature issues opened

None. The one source has its review in `docs/literature/covered-calls-uncovered.md`, and I read no new source: this was an unattended run. Issue #4289 reports the stale `ticker(SPY)` read.
