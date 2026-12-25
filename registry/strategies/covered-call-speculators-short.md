# Sell calls while futures speculators lean short

Draw `draw-1225123151`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling calls on the S&P 500 pays most while large speculators lean short in its futures.
- **Rule:** Each week, hold `CBOE-BXM` while speculators' net share of open interest is at or below its three-year mean, else `SPY`.
- **Result:** Sharpe +0.47 against +0.49 for the two in equal shares from 2002 to 2026, with a drawdown of 53% against 48%; candidate.

## The claim

At the start of each week, read how large speculators are placed in E-mini S&P 500 futures. While their net position, as a share of open interest, is at or below its mean of the last three years, hold `CBOE-BXM`: the S&P 500 with a one-month at-the-money call sold each month. Otherwise hold `SPY`, with no call sold. This earns a higher Sharpe ratio, after costs, than the two held in equal shares.

## The mechanism

- **The seller of an index option is paid by those who want insurance.** On average, implied variance is above the variance that follows. A covered call at the money carries the same short option as a sold put.
- **The pay should grow with the demand.** Dealers can't hedge an option perfectly. So when more investors want protection, dealers ask more for it. Speculators who lean short in futures are a sign of the same fear, in a market where their positions are published each week.
- **The call costs its seller most in a strong rise.** If speculators have some skill, stocks rise less while they lean short. Then the sold call gives up less.
- **Who loses to it.** The investor who buys protection late, after the crowd has turned fearful, and pays the higher price.

Against it:

- **The crowd may be wrong at the lows.** Speculators can be most short just before a rebound. Then the rule sells the call that caps the rebound.
- **Futures positions aren't option demand.** A fund can be short futures against stocks that it holds, or as one leg of an arbitrage. Such a position says nothing about fear.
- **The option is fixed between rolls.** `CBOE-BXM` sells its call once a month, on the third Friday. A switch in the middle of the month buys a call that was priced earlier.
- **The report is late.** It holds a Tuesday's positions and comes out on the Friday. The VIX holds the same fear at once.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Its sample ends in February 2003, and it was published online on 10 April 2008. It finds that sellers of S&P 500 variance were paid on average. It supports the sale of the option. It tests no positions of futures traders, so the timing is this thesis's own step.
- **Wang, C. (2003).** Investor sentiment, market timing, and futures returns. *Applied Financial Economics* 13(12). Only its abstract was read, for `es-speculator-sentiment`. It says that large speculators' sentiment in S&P 500 futures is a price continuation indicator.
- **Gârleanu, N., Pedersen, L. H. and Poteshman, A. M. (2009).** Demand-Based Option Pricing. *Review of Financial Studies* 22. I name it from memory and have not read it in this run. As I recall it, demand that dealers can't hedge raises option prices. This draw opens a literature issue for it.

**Hindsight.** I have read these results, so the thesis isn't blind:

- `es-speculator-sentiment` held E-mini futures only while speculators leaned long, with the same signal. It was rejected: it had a lower Sharpe ratio than futures held throughout. So the signal didn't time stocks. This thesis needs it to time the option sale.
- `covered-call-when-options-dear` moves between the same two tickers each quarter on the VIX less realised volatility. It is a candidate with a lower Sharpe ratio than `SPY`.
- I know the dates of the crashes since 2002. I have computed no return for this rule.

## What the dependency graph says

`CBOE-BXM`, `SPY` and `COT-ES` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. So the thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM`, copied with listed options, and `SPY`. The harness charges the rolls and the switches.
- **Signal:** `noncomm_net` over `open_interest` in the CFTC's legacy report on the E-mini S&P 500 (`legacy.ES`). Each report is read only from its release.
- **Holding:** 100% in `CBOE-BXM` while the z-score of the signal over the last 156 reports is at or below 0, else 100% in `SPY`. The book is always invested.
- **Rebalance:** weekly, on daily bars.
- **Benchmark:** the default, which is the two held in equal shares.
- **Parameters:** `window: 156` and `zero: 0`, both taken from `es-speculator-sentiment`. This draw will try no other value.

## The result expected, and what refutes it

Expected: a Sharpe ratio up to 0.05 above that of the two in equal shares. The two hold the same stocks, so a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than its own choices moved to random dates.

## The test

`uv run python scripts/backtest.py covered-call-speculators-short`, on 2026-12-25. The test covers daily bars from 2002-03-26 to 2026-12-24 (6,229 periods), with trading costs and the monthly roll cost. The verdict's excess check also takes UK tax. It is one trial, and no parameter changed after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.990 over 1 trial against the level of 0.95. That check asks only whether the rule beats bills, and any mix of these two does so because it holds stocks. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.068 below the benchmark's (one-sided p = 0.99).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Maximum drawdown:** 52.5%, over the cap of 50%.

These returns are after costs and before UK tax:

| 2002 to 2026 | The rule | The two in equal shares, reset weekly |
| --- | --- | --- |
| Return a year | +7.6% | +7.7% |
| Volatility | 16.6% | 16.0% |
| Sharpe ratio | +0.47 | +0.49 |
| Max drawdown | −52.5% | −47.8% |

The rule's alpha after the Fama–French five factors and momentum is −1.3% a year (standard error 1.0%).

**Did the thesis hold?** No. All three refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of the two in equal shares | **No**, +0.47 against +0.49 |
| Mean excess above zero, after costs and tax | **No**, −0.009% a period |
| Better than its own choices moved to random dates | **No**, percentile 56 (see below) |

The figures from here on are my own computations. They use the two tickers' daily closes and the choices rebuilt from the released reports. The rebuilt choices agree with the record on 99.97% of the 3,416 days when the two tickers moved at least 0.2 points apart.

**Random dates.** I moved the rule's own sequence of choices to 2,000 random starting dates, before costs. That keeps the share of time in each ticker and the lengths of the holdings. The rule's mean return is at percentile 56 of these, and its Sharpe ratio at percentile 52. The harness's own check records p = 1.000, but it tests nothing here. The exposure dips below 99.9% on 45 of the days, so the check shuffles how much the book holds and not which ticker (#4238).

**Speculators don't say when the call pays.** The rule held `CBOE-BXM` on 53% of the days, and switched 121 times, about five a year. Before costs, `CBOE-BXM` returned less than `SPY` in both states:

| State | `CBOE-BXM` less `SPY`, a year | Standard error |
| --- | --- | --- |
| Speculators lean short, call sold | −3.9% | 2.0% |
| Speculators lean long, no call | −4.6% | 2.1% |

The gap between the states is 0.7 points a year, with a standard error of 2.9 from a bootstrap in blocks of 63 days. So the test finds no timing skill, but it can't exclude a gain or a loss of a few points a year. Stocks also did about as well in both states: `SPY` earned 9.5% a year over bills while speculators leaned short, and 9.2% while they leaned long.

**By span,** as Sharpe ratios over bills. The rule and the equal shares are after costs. The two tickers are before costs:

| Span | Days with the call sold | The rule | Equal shares | `CBOE-BXM` | `SPY` |
| --- | --- | --- | --- | --- | --- |
| March 2002 to 2009 | 61% | +0.05 | +0.10 | +0.16 | +0.08 |
| 2010 to 2019 | 42% | +0.85 | +0.77 | +0.64 | +0.89 |
| From 2020 | 59% | +0.47 | +0.52 | +0.37 | +0.62 |

**Where it failed:**

- **2008.** From 2007-10-09 to 2009-03-09, the call was sold on only 38% of the days. The rule lost 51.5%, against 47.5% for the equal shares. Speculators leaned long for most of the fall, when the premium would have helped.
- **The rebound of 2020.** The rule had sold the call through all of the crash and the rebound. From 2020-02-19 to 2020-03-23 it lost 30.2%, against 31.8% for the equal shares. From then to the end of August it gained 26.7%, against 41.4%. This is the case that the thesis feared: speculators were short at the low, and the call capped the rise.

The better Sharpe ratio of 2010 to 2019 is one span of three, seen after the test. The rule held `SPY` for more of the days then, in the span when `SPY` led by most. I take no revision from it.

**After the source.** After Carr and Wu's sample ends in February 2003, the harness gives a Sharpe ratio of +0.66 against +0.71, on a basis that doesn't subtract bills. The mean excess is −0.001% a period. The paper tests no positions, so this doesn't test its own finding.

## What it had to do without

- **Option demand itself.** Futures positions stand in for the demand for index options. The rule doesn't read who buys the options.
- **A signal at the roll.** `CBOE-BXM` sells its call on the third Friday, and the rule can enter in any week. So it often held a call sold under an earlier report.
- **Costs before 2008.** The roll costs come from quotes of 2008 to 2026, and spreads were probably wider before.

## Literature

- Issue #4280: Gârleanu, Pedersen and Poteshman, opened by this draw.
- Issue #1830: Wang (2003), opened by `es-speculator-sentiment`.
