# One-month momentum between sellers and buyers of S&P 500 options

Draw `draw-1227084515`: a revision of `option-overlay-momentum`, as a new trial in its family. This thesis is committed before any test.

## In brief

- **Claim:** The option trade that paid best over the last month, selling or buying, keeps paying best in the next one.
- **Rule:** Each month, hold the two of four Cboe option indices with the highest return over the last 21 trading days.
- **Result:** Sharpe +0.57 against +0.52 for the four bought and held from 1986 to 2026, with a drawdown of 37% against 43%; candidate.

## The claim

Four Cboe indices hold the S&P 500 and add one option trade each month. `CBOE-BXM` and `CBOE-BXMD` sell calls. `CBOE-PPUT` buys puts, and `CBOE-VXTH` buys VIX calls. Each month, hold the two with the highest return over the last month. This earns more, after costs, than the four held in equal shares, and with a higher Sharpe ratio.

## What failed, and what changes

`option-overlay-momentum` ranks the same four on their 12-month return without the most recent month. It lost to the equal shares, and its write-up says why: the rule arrived late. In October 2008 it held both call sellers, and they lost 18 points to the two buyers. It still held them in November, and lost 9 more. It moved in December.

The skipped month held the news. So this revision ranks on the most recent month alone. Nothing else changes: the tickers, the two holdings, the monthly rebalance and the benchmark stay the same.

## The mechanism

All four hold the same stocks, so a rank of their returns is mostly a rank of the option trades. The option buyer gains when the index moves far, and the seller gains when it drifts.

- **Large moves cluster by the month.** Moreira and Muir (2017) find that last month's volatility predicts this month's well. Twelve months is too long a window for a state that lasts for weeks.
- **There is no reason to skip a month.** The source of the first rule skips the last month because single stocks tend to reverse over it. Here the rank compares option trades on one index, not single stocks.
- **Who loses.** Funds that sell calls or buy puts on a fixed schedule trade the same side in every state. They pay the side that the state rewards.

The case against it has three parts.

- The VIX rises at once in a crash, so protection is dear just when this rule buys it. Moreira and Muir also find that volatility barely predicts the return. An option buyer gains only if the moves are larger than the price allowed for.
- The rule can't hold the buyers in the first month of a crash that follows a calm month. That month decided most of the first rule's loss in March 2020.
- A one-month rank changes often, so it pays more in spreads and tax.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4). Its review is `docs/literature/volatility-managed-portfolios.md`. The sample ends in 2015. It scales factors by last month's variance. It ranks nothing and tests no option strategy, so the step to a rank of option trades is this thesis's own.
- Asness, C., Moskowitz, T. and Pedersen, L. (2013). Value and Momentum Everywhere. *Journal of Finance* 68(3). Its review is `docs/literature/value-momentum-everywhere.md`. It gives the first rule's signal, which this revision leaves.

**Hindsight.** This revision comes from the first rule's result, so its test is not a clean one. I know from that write-up that the two buyers led by 6 points in both December 2008 and April 2020, the months after the two crashes. A one-month rank probably holds the buyers in both. So a gain that rests on those two months is weak evidence. I have not computed any return of this rule.

## What the dependency graph says

None of the four tickers has a report in `docs/tickers/`. The thesis uses no edge from the graph.

## The exact rule

- Tickers: `CBOE-BXM`, `CBOE-BXMD`, `CBOE-PPUT` and `CBOE-VXTH`.
- Rebalance: monthly, on daily bars.
- Score: the return over the last 21 bars, with no skip.
- Holding: the two highest scores, half the book each. The book is always fully invested.
- Benchmark: the harness's default, which is the four held in equal shares.
- Parameters: `lookback: 21` is one month of trading days. `holdings: 2` is the first rule's. This draw will try no other value.

The harness starts when two tickers have a score. So there is no choice to make until `CBOE-BXM` joins in 2002, and the full choice of four starts in 2006 with `CBOE-VXTH`. The write-up will show that last span on its own.

## The result expected, and what refutes it

Expected: a small gain over the equal shares, most of it in 2008 and 2020, and a smaller drawdown than the first rule's 49%.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the four in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.

## The test

`uv run python scripts/backtest.py option-overlay-momentum-one-month --family`, on 2026-12-27. It used daily bars from 1986-08-04 to 2026-12-24 (10,172 periods), with costs, the monthly roll cost and UK tax. It is the second trial of its family. No parameter changed after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted on one of its three tests.** The rule beats the equal shares before UK tax and loses to them after it.

| 1986 to 2026, net of costs and before UK tax | The rule | The four, bought and held |
| --- | --- | --- |
| Total | +4,937% | +3,649% |
| Return a year | +10.2% | +9.4% |
| Volatility | 14.1% | 13.6% |
| Sharpe ratio | +0.57 | +0.52 |
| Max drawdown | −37.0% | −42.9% |

The four rebalanced to equal shares give a Sharpe ratio of +0.51.

The three tests of the thesis:

- **Net Sharpe ratio: passed.** It is +0.57 against +0.52, before UK tax.
- **Mean excess after costs and tax: failed.** The mean excess is −0.002% a day. After tax, the rule's monthly Sharpe ratio over bills is 0.020 below the benchmark's (one-sided p = 0.87). The rule changes its holdings in two months of three, so it pays tax on gains that the benchmark defers.
- **Random choices with the same exposure: passed.** The rule is at percentile 97 (p = 0.03). So it qualifies for the shared pool.

Two more checks from the harness:

- **StepM** does not reject a zero alpha at a family-wise error of 10%. The alpha after the Fama–French five factors and momentum is +1.2% a year, with a standard error of 1.3%.
- **The deflated Sharpe ratio** passes, at 1.000 over 2 trials. It asks only whether the rule beats bills, and any book of these four does so because it holds stocks.

**After the source.** The sample of Moreira and Muir ends in 2015. After it, the harness gives a Sharpe ratio of +1.01 against +0.89, without subtracting the bill rate. That span holds March 2020, which decides most of the gap, as shown below.

**By span.** These are my own computations from the record's daily returns, over bills, times √252. So their level differs from the table above. The standard error is of the gap, from a bootstrap of the paired returns in blocks of 63 days.

| Span | Sharpe, the rule | Sharpe, bought and held | Standard error of the gap |
| --- | --- | --- | --- |
| August 1986 to April 2002, mostly no choice | +0.48 | +0.51 | 0.02 |
| May 2002 to April 2006, two of three | +0.54 | +0.43 | 0.06 |
| May 2006 to 2026, two of four | +0.58 | +0.50 | 0.08 |

From May 2006, the rule returned 9.6% a year against 8.0%. The first rule returned 7.0% in the same span, with a drawdown of 49%.

## Did the thesis hold?

In part. The change fixed the fault that it aimed at, but the data do not show a lasting gain.

I rebuilt the holdings from the closes. Their returns have a correlation of 0.9998 with the record's. The harness trades at the close of a month's first bar. So "a month" below runs from the second bar of that month to the first bar of the next. I compared the two indices held with the two left out, before costs, in each of the 248 months from May 2006.

- **The rule arrives in time.** It held both buyers in November 2008 and in March 2020. The first rule held both sellers in November 2008, and it did not hold `CBOE-VXTH` in March 2020.
- **The gain is not measured well.** The two held returned 3.3% a year more than the two left out, with a standard error of 2.4%.
- **One month gives most of it.** In March 2020 the two held led by 40 points, because `CBOE-VXTH` rose 42% while the other three fell. Without that month, the lead is 1.4% a year, with a standard error of 1.4%. The rule's Sharpe ratio in this span is then +0.53 against +0.50.
- **The two months that I named as hindsight matter little.** The rule held both buyers in December 2008 and April 2020, as I expected. They led by 2 and 6 points.
- **It fails when a crash follows a calm month.** In August 2011 it held both sellers, and they trailed the buyers by 8 points.

The rule was in both sellers in 105 of the 248 months and in both buyers in 74. It changed its holdings 165 times.

## What it had to do without

- **Live history.** `CBOE-VXTH` launched in 2011, and Cboe back-tested its values before then. So 2008 is in the back-tested part.
- **Roll costs and spreads in a crisis.** `roll_bps` is a mean of 2008 to 2026, and the cost and spread of `CBOE-VXTH` are estimates, because the repo holds no VIX option chain. The rule buys that index in volatile months, when its true spread is probably wider. So the net result is probably too high.
- **More crashes.** The full choice of four covers 20 years, and one month decides most of its gain.

## Literature

Both sources have their reviews in `docs/literature/`. So this draw opens no literature issue.
