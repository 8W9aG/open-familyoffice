# Sell the call near the high, and keep the stock exposure level after a fall

Draw `draw-1225202241`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high`. I commit this thesis before any test.

## In brief

- **Claim:** Selling calls near the high, with a level stock exposure after a fall, beats the covered call held all the time.
- **Rule:** Each day, hold `CBOE-BXM` while `SPY` is within 10% of its one-year high, and 62% in `SPY` with bills otherwise.
- **Result:** Sharpe +0.45 against CBOE-BXM's +0.42 from 2002 to 2026, with a drawdown of 35% against 40%; candidate.

## The claim

Hold the covered call while the S&P 500 is within 10% of its one-year high. After a deeper fall, hold 62% in the index and 38% in Treasury bills, with no call sold. This earns a higher net Sharpe ratio than the covered call held all the time, with a smaller drawdown.

## What failed, and what this changes

`covered-call-near-high` moved from the covered call to `SPY` at 100% after a fall. The covered call has a beta of about 0.62, so the gate also raised the stock exposure. It did so when `SPY`'s volatility was 32.7% a year, against 13.5% near the high. Its Sharpe ratio was 0.39, against 0.48 for the two in equal shares.

This revision holds `SPY` at 62% after a fall. So the gate now changes only the sold call, and the stock exposure is about the same on both sides. The gate, its window and its floor don't change.

## The mechanism

- **The sold call adds stock risk after a fall.** When the index falls, the delta of a call sold before the fall goes to zero. The covered call then moves almost one for one with the index. Israelov and Nielsen call this part equity timing. It had 26% of the covered call's risk and a return with a t-statistic of 0.4. The fixed 62% doesn't have this drift.
- **The next call caps the rebound.** The call sold after a fall has a strike near the low. A holding of 62% in stocks keeps 62% of a further fall and 62% of the rebound. The covered call keeps most of the fall and little of a fast rebound.
- **Who is on the other side.** It is the investor who holds a covered call through a fall for its income, and gives the rebound to the buyer of the call.

Against it:

- **The call is dear after a fall.** The VIX is high then, and the rule gives up the largest premiums.
- **The switch can sell the low.** The covered call has a delta near one after a fall. The move to 62% then cuts the stock exposure before a rebound.
- **Near the high, the call may still earn nothing.** The rule doesn't change that part.
- **Each switch costs a spread,** and the rule trades `SPY` a little each day to hold 62%.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). The beta of 0.62 is theirs. They hedge the drift of the delta every day, and don't test a gate on the drawdown.

**Hindsight.** This idea comes from the write-up of `covered-call-near-high`, on the same sample. That write-up shows that `CBOE-BXM` less 0.62 times `SPY` returned −1.2% a year after a fall, with a standard error of 3.6. It also gives the returns in the large falls and rebounds. So I know the sign of the gain that this rule seeks, and that it is small and uncertain. It is not independent evidence. I have computed no return or risk of this rule.

## What the dependency graph says

`CBOE-BXM` and `SPY` have no report in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: `CBOE-BXM` bought and held, because it has about the same stock exposure and always sells the call.
- Rebalance: daily, on daily bars.
- Signal: `SPY`'s last close over its highest close of the last 252 trading days, with dividends excluded.
- Condition: when the signal is 0.90 or more, 100% in `CBOE-BXM`. Otherwise, 62% in `SPY` and the rest in bills.
- Parameters: `year: 252` and `floor: 0.9`, as in the parent. `beta: 0.62`, from the paper and not tuned. `one: 1` only tells the two tickers apart. This draw will try no other value.
- Timing: the rule acts on day d, reads the closes up to d − 1, and fills at the close of d.
- Costs: the registry's spread of each ticker and the roll cost of `CBOE-BXM`.
- Sample: from 2002, when `CBOE-BXM` starts.

## The result expected, and what refutes it

Expected: a Sharpe ratio from 0 to 0.10 above that of `CBOE-BXM`, and a drawdown a few points smaller. The call is sold on 80% of the days, as in the parent. The label may be `candidate` even if the thesis fails, because the rule holds stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXM`.
- The maximum drawdown is as large as that of `CBOE-BXM`, or larger.
- On the days after a fall, 62% in `SPY` returned no more on average than `CBOE-BXM`, each over bills.

## The test

`uv run python scripts/backtest.py covered-call-near-high-level-beta --family`, on 2026-12-25. It ran once, on daily bars from 2002-03-26 to 2026-12-24 (6,229 periods), with each ticker's spread and the roll cost of `CBOE-BXM`. The deflated Sharpe ratio counts two trials: this rule and its parent. The parent's rerun changed no return. Its deflated Sharpe ratio fell from 0.975 to 0.967, and its verdict is still `candidate`.

## The result

**Verdict: `candidate`. None of the three refutations came true, but the gain is too small to tell from chance.** The label rests on the deflated Sharpe ratio, 0.984 against the level of 0.95. That check asks only whether the rule beats bills. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.024 below the benchmark's (one-sided p = 0.79). Before tax, the rule is ahead. After it, it is behind.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Shared pool:** it does not qualify. The null test gives p = 0.096 against the level of 0.05.

These returns are net of costs and before UK tax:

| 2002 to 2026 | The rule | `CBOE-BXM` |
| --- | --- | --- |
| Total | +344% | +314% |
| Return a year | +6.2% | +5.9% |
| Volatility | 12.2% | 13.7% |
| Sharpe ratio | +0.45 | +0.42 |
| Max drawdown | −35.3% | −40.3% |

The rule's alpha after the Fama–French five factors and momentum is −1.2% a year (standard error 0.7%).

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXM` | Yes, +0.45 against +0.42 |
| Smaller maximum drawdown | Yes, 35.3% against 40.3% |
| 62% in `SPY` returned more than `CBOE-BXM` after a fall | Yes, by 0.7 points a year, with a 95% interval from −6.0 to +7.9 |

The figures from here on are my own computations from the record's daily returns, net of costs and before UK tax. The intervals come from a circular block bootstrap in blocks of 63 days, with 4,000 draws. The Sharpe ratios below are over bills, with no adjustment for autocorrelation. By that formula, the rule is 0.05 ahead, with a 95% interval from −0.07 to +0.15.

**The gate cut the risk after a fall, and added little return.**

| State | Days | The rule over bills, a year | `CBOE-BXM` over bills, a year | The rule's volatility | `CBOE-BXM`'s volatility |
| --- | --- | --- | --- | --- | --- |
| Within 10% of the high | 4,982 | +4.7% | +4.7% | 9.2% | 9.2% |
| After a deeper fall | 1,247 | +6.4% | +5.6% | 20.3% | 24.6% |

The lower volatility agrees with the first part of the mechanism: a call sold before a fall loses its delta, and the covered call then moves more like the index. The change from the parent did what it was made to do. The parent's drawdown was 51.3%, and its Sharpe ratio 0.39.

**One year made the gain.** I looked at the years after the test. The sum of the rule's daily gaps over `CBOE-BXM` after a fall was +11.6 points in 2020, +6.8 in 2008 and +4.7 in 2022. It was negative in 9 of the 15 years that had such days, and the 14 years without 2020 sum to about −8 points.

**The rebound wasn't always better.** I chose these spans after the test, and they are the parent's:

| Span | The rule | `CBOE-BXM` |
| --- | --- | --- |
| 2007-10-10 to 2009-03-09 | −34.1% | −39.2% |
| 2009-03-10 to 2010-04-23 | +46.8% | +51.9% |
| 2020-02-20 to 2020-03-23 | −23.8% | −30.2% |
| 2020-03-24 to 2020-08-31 | +31.9% | +26.7% |
| 2022-01-04 to 2022-10-12 | −12.0% | −17.3% |
| 2022-10-13 to 2023-07-31 | +16.8% | +19.4% |

The rule lost less in all three falls. It gained more in only one of the three rebounds, the fast one of 2020. In 2009 and 2022, the calls' premiums were worth more than the rise that they capped. So the second part of the mechanism holds only for a fast rebound.

**By span:**

| Span | Days with the call sold | The rule | `CBOE-BXM` |
| --- | --- | --- | --- |
| March 2002 to 2009 | 63% | +0.15 | +0.15 |
| 2010 to 2019 | 93% | +0.57 | +0.62 |
| From 2020 | 81% | +0.56 | +0.36 |

- **After the source.** The rule trailed `CBOE-BXM` before Israelov and Nielsen's sample ends in 2014, at +0.43 against +0.44. It led after it, at +0.85 against +0.75, on a basis that doesn't subtract bills. The mean excess after the date is above zero, so the `after the source` check passes. The year 2020 is in that span. The paper doesn't test this gate.
- **What I expected and what came.** I expected a Sharpe ratio from 0 to 0.10 above `CBOE-BXM`'s and a drawdown a few points smaller. The gap was 0.03 and 5 points. The parent's write-up had already shown the sign of this gain on the same sample, so it is weak evidence. The rule switched 99 times.

## What it did without

- **The delta of each day.** The 62% is an average over the paper's sample. The covered call's stock exposure moves between about zero and one, so the two sides match only on average.
- **A switch at the roll.** The gate can turn on any day, so the rule often entered a call sold up to a month before.
- **Many large falls.** Only 20% of the days are after a fall of 10%, in a few long blocks.
- **Costs before 2008.** The roll cost comes from quotes of 2008 to 2026. Spreads were probably wider before.

I list no dataset under `wanted`. Better deltas would not add more large falls, and those limit this test.

## Literature issues opened

None. The one source has its review in `docs/literature/covered-calls-uncovered.md`, and I read no new source: this was an unattended run.
