# A covered call while banks ease, with gold trend, under shrunk minimum variance

Draw `draw-1226205616`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested five strategies and `shrunk_min_variance` weighting. I use the weighting and one of the strategies, `covered-call-lending-standards`. I leave out the other four:

- `covered-call-near-high` holds the same S&P 500 with calls sold, so it adds no second source of return.
- `crypto-momentum-180d-correction-capped` and `ihe-post-drop-reversion` are rejected units.
- `ibkr-jpm-broker-vs-money-center-bank` holds one of two US financial stocks, which fall with the covered call when credit fails.

In their place I add one weekly rule from another market, `gold-dollar-trend-dxy`.

## In brief

- **Claim:** Gold on trend gives a gated covered call a second source of return, so the pair beats the better rule alone with a smaller drawdown.
- **Rule:** Each week, hold `covered-call-lending-standards` and `gold-dollar-trend-dxy` at shrunk minimum-variance weights over 252 days, with no capital for a rule in bills.
- **Result:** Sharpe +0.54 against buy and hold's +0.62 from 1986 to 2026, with a drawdown of 32% against 40%; candidate.

## The claim

Gold held on trend gives the gated covered call a second source of return with low correlation. With shrunk minimum-variance weights, the pair has a higher net Sharpe ratio than the better of the two rules alone, and a smaller maximum drawdown than the covered call alone.

## The mechanism

- **The covered call is paid for bearing falls in stocks.** It earns the stock premium and a premium for the call it sells, and it loses in each large fall (Israelov and Nielsen, 2015). Its gate moves it to bills when more banks tighten their loan standards.
- **Gold is paid for something else.** It pays no coupon, and it is priced in dollars. It gains when the dollar or real rates fall. `docs/tickers/GLD.md` gives it a beta to `SPY` near zero.
- **The two gates close for different reasons.** One reads a quarterly survey of banks, and the other reads the trends of the dollar and of gold. When banks tighten and the covered call is in bills, the gold rule can take the capital.
- **The weighting suits this pair.** Minimum variance reads no mean returns. Earlier portfolios here failed because it gave the capital to a quiet sleeve that earned little (`shrunk-min-variance`). Here neither sleeve is quiet, and both have earned about the same for their risk, so there is no such trap.
- **Who loses.** Nobody new. The members' own write-ups say who pays each premium. The portfolio claims only that the two risks offset each other.

**Against it.** A rule in bills has weight 0, and the other one then takes all of the capital. So the pair is diversified only while both gates are open. With one open, the portfolio has the full risk of one asset. The covered call was open for 52% of its test and the gold rule for 74% of its own, so I expect both to be open on about 40% of days. That is my estimate from the two shares, as if they were independent.

## The sources

- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: a long-only constraint on minimum variance acts like shrinkage.
- Ledoit and Wolf (2004), reviewed in `docs/literature/honey-shrunk-covariance.md`: the shrinkage target of the weighting.
- Israelov and Nielsen (2015), reviewed in `docs/literature/covered-calls-uncovered.md`: what a covered call earns.
- The members' write-ups, for the sources of each rule.

These are sources of the method or of one member. None tests this pair, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I chose the members with their records known: a Sharpe ratio of +0.60 for the covered call and +0.51 for the gold rule. I know that gold rose strongly from 2005 to 2011 and again from 2023. `docs/tickers/GLD.md` (data through 2026-12-10) also proposes gold as the hedge of a stock portfolio. I have not computed the correlation of the two rules, or any return of the pair. The deflated Sharpe ratio counts one trial, which is too few.

**Why this gold rule.** The family of `gold-dollar-trend` has six members. I take `gold-dollar-trend-dxy` because it holds only gold or bills. It is not the member with the highest Sharpe ratio. The others that beat it hold currencies too, or were fitted to its failures.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. `CBOE-BXMD` has no report. The portfolio uses no edge.

## The exact rule

- Members: `covered-call-lending-standards` (quarterly) and `gold-dollar-trend-dxy` (weekly).
- `weighting: shrunk_min_variance`, `window: 252`. The window is the one that the option portfolios here already use. It is not tuned, and this draw tries no other value.
- A member in bills has weight 0. If both are in bills, the portfolio is in bills.
- No buffer, no leverage, and the harness's default venue, costs and tax.

## The result expected, and what refutes it

The gold rule's record starts in May 2005. Before that, the portfolio is the covered call alone. So its drawdown over the whole test can't be smaller than the covered call's 32%, which came from 1998 to 2002. The tests below therefore use the **shared span**: from the first day of the gold rule's own record. The Sharpe ratios are over bills.

Expected on the shared span: a Sharpe ratio from +0.60 to +0.85, a daily correlation between the members from 0 to +0.2, and more capital in the covered call than in gold while both are open.

Refuted if any of these is true on the shared span:

1. The portfolio's Sharpe ratio is at or below that of the better member alone.
2. Its Sharpe ratio is at or below that of the same two members in equal shares (`1/N`). Then the weighting adds nothing.
3. Its maximum drawdown is not smaller than that of the covered call alone.
4. The daily correlation of the two members, on days when both hold a position, is +0.3 or more. Then the mechanism is wrong.

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-covered-call-gold-trend-minvar`, from 1986-06-23 to 2026-12-24 (10,204 periods). It is one trial. The first survey is from 1990, so the portfolio is in bills until then.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, and StepM rejects zero alpha. Both compare with bills, not with the benchmark. The check against the benchmark fails: after costs and UK tax, the monthly Sharpe ratio over bills is 0.056 below that of the two tickers bought and held (one-sided p 0.90).

From the harness's record, net of costs and before UK tax:

| Metric | This portfolio | `CBOE-BXMD` and `GLD` bought and held |
| --- | --- | --- |
| Total | +3,140.9% | +6,844.2% |
| A year | +9.0% | +11.0% |
| Volatility | 11.5% | 14.0% |
| Sharpe ratio | +0.54 | +0.62 |
| Max drawdown | −31.9% | −39.7% |

The mean weights were 57% on the covered call and 43% on the gold rule. The gross exposure was 66% on average. Costs took 4% of the Sharpe ratio before costs.

**Did the thesis hold? No.** Three of its four refutations came true on the shared span, 2005-05-24 to 2026-12-24 (5,432 periods). These figures are my own computations from the record's daily returns, net of costs and before UK tax. The `1/N` column is the mean of the two members' daily returns, so a member in bills keeps its half in bills.

| Shared span | This portfolio | Covered call alone | Gold rule alone | `1/N` |
| --- | --- | --- | --- | --- |
| Sharpe ratio over bills | +0.65 | +0.68 | +0.50 | +0.76 |
| A year | +10.0% | +8.0% | +8.7% | +8.8% |
| Volatility | 13.3% | 9.3% | 15.5% | 9.3% |
| Max drawdown | −31.9% | −17.7% | −49.3% | −21.5% |

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of the better member | **No**, +0.65 against +0.68 |
| Sharpe ratio above that of `1/N` | **No**, +0.65 against +0.76 |
| Drawdown smaller than the covered call's | **No**, 31.9% against 17.7% |
| Correlation below +0.3 while both are open | Yes, +0.10 |

The harness's own `1/N` run over the whole test agrees. Its Sharpe ratio was above the portfolio's by 0.04, and its drawdown was 21.0%.

**The two risks do offset each other, but the weighting does not use that.** The correlation is as low as I expected. The harm comes from the days when only one gate is open:

| Days on the shared span | Share of days | Share of variance | Volatility of this portfolio |
| --- | --- | --- | --- |
| Both open | 38% | 29% | 11.6% |
| Gold only | 36% | 63% | 17.6% |
| Covered call only | 11% | 8% | 11.4% |
| Neither | 14% | 0% | 0.4% |

On the days when only gold was open, the weights gave it all of the capital. Those days carry 63% of the variance. So the rule holds its largest risk when it has nothing to offset it. `1/N` keeps the idle half in bills, and so halves the position.

**The drawdown shows it.** The portfolio fell 31.9% from 2012-02-28 to 2015-09-15, in gold's long fall. The covered call's own fall of 32.0% was from 2001-07-02 to 2002-10-09. The two sizes are close by chance. The thesis said that the second one came from 1998 to 2002, which was too wide.

**Minimum variance added nothing while both were open.** On those days, the Sharpe ratio was +0.97 for the portfolio and +1.03 for `1/N`.

**The gaps are not separated from zero.** A circular block bootstrap, with blocks of 63 days, gives these 95% intervals for the portfolio's Sharpe ratio less another's: −0.43 to +0.34 against the covered call, and −0.28 to +0.06 against `1/N`. So the test rejects the claim of a gain. It does not prove a loss.

**By span,** the Sharpe ratio of the portfolio was below the covered call's in each of the three:

| Span | This portfolio | Covered call alone | Gold rule alone | `1/N` |
| --- | --- | --- | --- | --- |
| 2005-05 to 2009 | +1.05 | +1.06 | +0.97 | +1.26 |
| 2010 to 2019 | +0.21 | +0.43 | +0.08 | +0.33 |
| From 2020 | +0.86 | +0.89 | +0.63 | +0.93 |

**What I expected and what came.** The Sharpe ratio, the correlation, the larger weight on the covered call and the share of days with both open were in the ranges that I gave. I named the full risk of one asset as the point against the thesis. It decided the result.

## What a revision could change

Keep the idle share in bills when a gate closes, with fixed weights of a half each. The table above already shows that `1/N` did better on this sample, so such a revision would be chosen by its result. It must count as a second trial and declare that.

## What it did without

- **Gold before November 2004.** `GLD` starts then, so the shared span has one long rise, one long fall and one more rise of gold. The survey and the covered call go back to 1990.
- **The members' own gaps.** The survey's release dates before 2010 are estimates, and the covered call's costs before 2008 are too low. Both are in the write-up of `covered-call-lending-standards`.

## Literature issues opened

None. Each source of the thesis has a review in `docs/literature/`. No new source was read, because this was an unattended run.
