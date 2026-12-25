# Buy puts while jobless claims rise, sell calls while they fall

Draw `draw-1224183308`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Rising jobless claims mark the months when bought puts pay more than sold calls.
- **Rule:** Each week, hold `CBOE-PPUT` while the 4-week mean of claims is above the 26-week mean, else `CBOE-BXMD`.
- **Result:** Sharpe +0.50 against +0.51 for the two bought and held from 1986 to 2026, with a drawdown of 41% against 46%; candidate.

## The claim

Two Cboe indices hold the S&P 500 and add one option trade each month. `CBOE-BXMD` sells a one-month 30-delta call. `CBOE-PPUT` buys a one-month 95% put. At the start of each week, hold `CBOE-PPUT` when the mean of the last 4 weekly initial claims for unemployment insurance is above the mean of the last 26, and `CBOE-BXMD` otherwise. This earns more, after costs, than the two held in equal shares, and with a higher Sharpe ratio.

## The mechanism

- **Selling options pays on average.** The buyers of index options pay for insurance, so a seller earns a premium in normal times. The seller loses when stocks move far.
- **Large moves cluster in recessions, and claims show a recession early.** The Department of Labor publishes each week's lay-offs on the Thursday after it. A recession lasts months, and lay-offs trend up through it. So a rising trend should mark the months when long falls are likely, and the put should then pay more than it costs.
- **Who loses to it.** Funds that sell calls or buy puts on a fixed schedule do so whatever the economy does. They hold the wrong side of the option trade when the economy turns.

The case against it is strong. Claims are public and closely watched, so the price of a put may already hold the news. Stocks also tend to turn before the economy. Then the rule buys puts after most of the fall, when they cost most. A fall that starts outside the economy, as in October 1987, gives no warning in claims.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. The sample ends in February 2003. It finds that sellers of S&P 500 variance earned a large premium on average. It supports the default side, which sells. It doesn't test claims or any other timing signal.
- The claims signal, with its 4 and 26 weeks, is that of the repo's own `ief-jobless-claims-trend`, which timed Treasuries and was rejected. No source here says that claims time option trades: that step is this thesis's own.

**Hindsight.** I know the dates of the recessions and crashes since 1987, and that claims jumped in late March 2020, after most of that fall in stocks. I have read the write-up of `sell-calls-uptrend-buy-puts-downtrend`, which moves between the same two indices each quarter on the 12-month trend of `SPY`. It is a candidate, and its whole advantage over `SPY` came before 2010. I have also read `option-overlay-momentum`, which was refuted because it bought protection late. This rule reads neither index's return and no stock price, so it is its own family. I have computed no return for this thesis.

## What the dependency graph says

`CBOE-BXMD`, `CBOE-PPUT` and `ICSA` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`, copied with listed options. The harness charges their rolls.
- Rebalance: weekly, on daily bars.
- Signal: FRED's `ICSA`, seasonally adjusted, as known at each bar. Before its first ALFRED vintage, the harness estimates each release's date, and the values are revised ones.
- Holding: 100% in `CBOE-PPUT` when `mean(ICSA, 4) > mean(ICSA, 26)`, else 100% in `CBOE-BXMD`. The book is always fully invested, so claims choose only the side of the option trade.
- Benchmark: the harness's default, which is the two held in equal shares.
- Parameters: `short: 4` and `long: 26`, both taken from `ief-jobless-claims-trend`. None is tuned, and this draw will try no other value.

`CBOE-CLL` and `CBOE-VXTH`, which the draw suggests, are left out. `CBOE-CLL` starts in October 2009, so it sees one recession. `CBOE-VXTH` starts in 2006, and its roll cost is an estimate.

## The result expected, and what refutes it

Expected: a small gain in the Sharpe ratio and a smaller drawdown, mostly from 2001 and 2008. The two indices hold the same stocks, so a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.

## The test

`uv run python scripts/backtest.py jobless-claims-option-side-weekly`, on 2026-12-24. The test covers daily bars from 1986-07-08 to 2026-12-23 (10,190 periods), with trading costs and the monthly roll cost. The verdict's excess check also takes UK tax. It is one trial, and the only one of its family. No parameter changed after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.999 over 1 trial against the level of 0.95. That check asks only whether the rule beats bills, and any mix of these two does so because it holds stocks. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.050 below the benchmark's (one-sided p = 0.99).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.

These returns are after costs and before UK tax:

| 1986 to 2026 | The rule | The two, bought and held | The two, rebalanced to equal shares |
| --- | --- | --- | --- |
| Return a year | +9.3% | +9.4% | +9.2% |
| Sharpe ratio | +0.497 | +0.515 | +0.499 |
| Max drawdown | −40.9% | −45.5% | −44.1% |

The rule's alpha after the Fama–French five factors and momentum is −0.8% a year (standard error 0.9%).

**Did the thesis hold?** No. All three refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of the two in equal shares | **No**, +0.497 against +0.515 bought and held, and +0.499 rebalanced |
| Mean excess above zero, after costs and tax | **No**, −0.007% a period |
| Better than random choices with the same exposure | **No**, p = 0.42 (see below) |

**The harness's own random-choice check passes, but it tests nothing here.** It reports p = 0.001, and so it also passes the rule as a pool candidate. It shuffles only how much the book holds. This rule always holds 100%, so all 1,000 random paths are the same path, and any mean above the benchmark's gives p = 0.001. Here the mean of the daily returns is above by 0.00001 percentage points a day. Issue #4158 reports this. So I ran the test that the thesis meant, after I saw the harness's figure. I moved the rule's own sequence of choices to 2,000 random starting dates, before costs. That keeps the share of time in each index and the lengths of the holdings. The rule's mean return is at percentile 58 of these, and its Sharpe ratio at percentile 57.

**Note (2026-12-25, #4158):** Shifting per-ticker weights on constant exposure moves the harness null to the 39.4th percentile (p = 0.606, net of costs). As a result, `pool candidate` changes from pass to fail, while the standalone verdict stays `candidate`.

The figures below are also my own computations. They use the two indices' daily closes and the choices rebuilt from `ICSA`. The rebuilt choices agree with the record on all 3,395 days when the two indices moved at least 0.2 points apart. The Sharpe ratios are over bills, so their level differs from the table above.

**Claims don't say which side pays.** The rule held `CBOE-PPUT` on 39% of the days, and switched 202 times, about five a year. Before costs, `CBOE-PPUT` returned less than `CBOE-BXMD` in both states:

| State | `CBOE-PPUT` less `CBOE-BXMD`, a year | Standard error |
| --- | --- | --- |
| Claims rising, puts held | −2.6% | 2.6% |
| Claims not rising, calls sold | −3.0% | 2.0% |

The gap between the two states is 0.4 points a year, with a standard error of 2.9 from a bootstrap in blocks of 63 days. So the test finds no timing skill, but it can't exclude a gain or a loss of a few points a year.

**By span:**

| Span | Days in puts | The rule | Bought and held | `CBOE-BXMD`, no costs | `CBOE-PPUT`, no costs |
| --- | --- | --- | --- | --- | --- |
| 1986 to February 2003 | 46% | +0.35 | +0.39 | +0.49 | +0.20 |
| March 2003 to 2009 | 50% | +0.31 | +0.33 | +0.38 | +0.19 |
| 2010 to 2019 | 24% | +0.74 | +0.78 | +0.76 | +0.82 |
| From 2020 | 33% | +0.54 | +0.53 | +0.49 | +0.61 |

**Where the mechanism worked and where it failed:**

- **2008 went as expected.** The rule held puts on 97% of the days from 2007-10-09 to 2009-03-09. It lost 40.9%, against 45.5% for the two bought and held. Nearly all of the help came in the last quarter of 2008, when it gained 0.2% and the two lost 15.7%.
- **The slow fall of 2000 to 2002 did not.** The rule held puts on 68% of the days and lost 38.3%, against 36.4%. A monthly put that starts 5% below the market leaves the holder the first 5% of each month's fall, and its price.
- **Fast crashes came with no warning.** In October 1987 and from 2020-02-19 to 2020-03-23, claims were not rising, so the rule had sold calls. In 2020 it lost 32.3%, and `CBOE-PPUT` lost 11.8%.
- **Costs are not the reason.** They take 0.3% a year. Before them, the rule's Sharpe ratio only equals that of the two bought and held after costs.

**After the source.** After Carr and Wu's sample ends in February 2003, the harness gives a Sharpe ratio of +0.76 against +0.74, on a basis that doesn't subtract bills. The mean excess rounds to zero. The paper says nothing about claims, so this doesn't test its own finding.

## What it had to do without

- **First-release claims before 2009.** ALFRED's first vintage of `ICSA` is from May 2009. Before it, the rule read revised values with new seasonal factors, which is a small advantage that a trader did not have.
- **Costs before 2008.** The roll costs come from quotes of 2008 to 2026, and spreads were wider before. The `wanted` entry would measure them.
- **Live index values for the early years.** Cboe back-tested the values from before each index's launch.

## Literature

The one source has its review in `docs/literature/`. This was an unattended run, so no new source was read, and this draw opens no literature issue.
