# Sell S&P 500 puts and hold VIX calls beside them

Draw `draw-1224203500`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** The premium from selling S&P 500 puts pays for VIX calls that cover the seller in a crash.
- **Rule:** Each month, hold half the book in `CBOE-PUT` and half in `CBOE-VXTH`.
- **Result:** Sharpe +0.59 against SPY's +0.58 from 2006 to 2026, with a drawdown of 39% against 55%; candidate.

## The claim

Each month, hold half the book in `CBOE-PUT` and half in `CBOE-VXTH`. `CBOE-PUT` holds Treasury bills and sells a one-month at-the-money S&P 500 put. `CBOE-VXTH` holds the S&P 500 and spends 0% to 1% of its value each month on VIX calls. The pair should earn a higher Sharpe ratio than `SPY`, with a smaller drawdown. The VIX calls should also add something that plain stocks beside `CBOE-PUT` don't.

## The mechanism

The seller of an index put is paid implied variance and pays out realised variance. On average the pay is larger. The loser is the investor who buys the put as insurance, and who accepts a poor average return to be rid of the risk.

The premium has a price: the seller loses most in a crash. That is when the book can least afford it, because its stocks fall too.

A VIX call pays in that same state. In a crash, implied volatility jumps, and a call bought far above the VIX can pay many times its cost. So the pair sells the common risk, a month that is a little worse than priced, and buys back part of the rare one. The put premium should pay for the calls.

`CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50, and most when it is between 15 and 30. So it stops buying when protection is at its dearest.

**The case against the rule.**

- VIX calls are insurance too, and their sellers want pay. The calls may cost more than the put premium earns, so the pair could sell one dear option and buy a dearer one.
- The two halves don't match. The put loses from any fall in the index. The calls pay only when volatility jumps, so a slow fall, such as 2022, can hurt both halves.
- Both halves hold much the same stock risk. Most of the pair's return is then the return of stocks, with about three quarters of their beta.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Its sample ends in February 2003, and it was published online on 10 April 2008. It finds that realised variance of the S&P 500 is far below its implied rate on average. It tests no VIX option and no hedge of the seller, so the pair is this thesis's own step.
- **Taleb, N. N. (2012).** Antifragile. Reviewed in `docs/literature/antifragile.md`. It argues for limited losses and open gains. The review notes that the book gives no test of this, so I take it only as the idea.

**Hindsight.** No span of the sample is clean.

- I know that VIX calls paid in March 2020.
- I have read the write-ups of `option-overlay-momentum` and of the put-writing family. They show that option buyers led sellers in October 2008 and in March 2020, and that `CBOE-PUT` had a Sharpe ratio of about +0.52 and a drawdown of 37% from 2007.
- I have not computed any return of `CBOE-VXTH`, or of this pair, before this commit.

## What the dependency graph says

Neither `CBOE-PUT` nor `CBOE-VXTH` has a report in `docs/tickers/`, and the draw suggested no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-PUT` and `CBOE-VXTH`.
- **Weights:** half the book each, always invested, with no leverage and no signal.
- **Rebalance:** monthly, on daily bars.
- **Benchmark:** `SPY` bought and held.
- **Parameters:** none. Equal shares are the default when nothing is estimated. I will try no other weight.

## The result expected, and what refutes it

I expect a Sharpe ratio 0.05 to 0.15 above that of `SPY`, about three quarters of its volatility, and a lower return a year. From 2009 stocks rose strongly, which hurts a seller of puts. So the gap may be too small for the harness's test of the excess.

The thesis is refuted if any of these is true:

- The monthly Sharpe ratio over bills, after costs and tax, is at or below that of `SPY`.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held alone over the same days. Then the calls did not hedge the seller.
- The pair's Sharpe ratio over bills is at or below that of half `CBOE-PUT` and half `SPY`, rebalanced monthly over the same days. Then the VIX calls added nothing, and only the put premium did. I will compute this comparison outside the harness, and it chooses nothing in the rule.

## The test

I ran `uv run python scripts/backtest.py put-write-with-vix-calls` once, on 2026-12-24. It used daily bars from 2006-04-04 to 2026-12-23 (5,214 bars), with quoted spreads and the monthly option rolls. It is one trial, and the only one of its family. I changed nothing after the thesis.

**The first nine months are not the pair.** `CBOE-PUT` starts in January 2007. Before that, the harness held only `CBOE-VXTH`. The comparisons below that I computed myself start on 2007-01-09, when both halves trade.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.997 over 1 trial against the level of 0.95. That check compares the pair with bills, and most books that hold stocks pass it. The checks against `SPY` don't pass:

- **Excess after costs and tax:** the monthly Sharpe ratio over bills is 0.003 above that of `SPY` (one-sided p = 0.47). That is no gap at all.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random times with the same exposure:** the pair is always fully invested, so it has no timing to test. It does not qualify for the shared pool.

| 2006 to 2026 | The pair | SPY held |
| --- | --- | --- |
| Total | +450.6% | +678.9% |
| Return a year | +8.6% | +10.4% |
| Volatility | 13.4% | 19.3% |
| Sharpe ratio | +0.59 | +0.58 |
| Max drawdown | −38.7% | −55.4% |

The returns are net of costs and before UK tax. Only the excess over the benchmark is after UK tax.

- **Factors:** the alpha after the Fama–French five factors and momentum is +0.7% a year (standard error 1.5%), with a market beta of 0.63.
- **After the source's sample:** the whole test comes after February 2003. The harness gives a Sharpe ratio of +0.73 against +0.68, and a mean excess of −0.011% a day, so the `after the source` warning fires. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. One of the three refutations came true, and the other two were close to it.

- **The Sharpe ratio against `SPY`** is above by 0.003, so this refutation did not come true. The gap is far inside the noise.
- **The drawdown** is 38.7%, against 37.2% for `CBOE-PUT` held alone. So this refutation came true: over the worst fall of the sample, the calls did not protect the seller.
- **The VIX calls against plain stocks:** the pair beats half `CBOE-PUT` and half `SPY`, so this refutation did not come true either. But one month gives the whole gap, as the last table shows.

The figures below are my own computations, from 2007-01-09. The Sharpe ratios are over bills, from daily returns, times √252, so their level differs from the first table. My copy of the pair charges the rolls but not the spreads, and its Sharpe ratio is within 0.001 of the harness's.

| From 2007 | Return a year | Volatility | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| The pair | +8.5% | 13.5% | +0.55 | −38.7% |
| Half `CBOE-PUT`, half `SPY` | +8.7% | 16.3% | +0.49 | −46.1% |
| `CBOE-PUT` alone | +6.9% | 13.8% | +0.44 | −37.2% |
| `CBOE-VXTH` alone | +9.4% | 16.6% | +0.52 | −43.3% |
| `SPY` | +10.3% | 19.6% | +0.52 | −55.4% |

The gap between the pair and half `CBOE-PUT` with half `SPY` is 0.06. Its standard error is 0.14, from a bootstrap in blocks of 63 days.

**The hedge worked in a fast crash and not in a slow one.**

| Fall | The pair | `CBOE-PUT` alone | Half `CBOE-PUT`, half `SPY` | `SPY` |
| --- | --- | --- | --- | --- |
| October 2007 to March 2009, max drawdown | −38.7% | −37.2% | −46.1% | −55.4% |
| 20 February to 23 March 2020, max drawdown | −8.4% | −29.0% | −31.4% | −33.8% |
| January to October 2022, max drawdown | −21.9% | −16.1% | −19.3% | −24.6% |

I named the slow fall as a risk in the thesis, with 2022 as the example. The pair fell further than `CBOE-PUT` there too, because half of it holds the whole index.

**One month carries the result.** These are the Sharpe ratios from 2007 with some months left out.

| Months left out | The pair | Half `CBOE-PUT`, half `SPY` | `SPY` |
| --- | --- | --- | --- |
| None | +0.55 | +0.49 | +0.52 |
| March 2020 | +0.50 | +0.56 | +0.57 |
| October 2008 | +0.60 | +0.58 | +0.58 |

Without March 2020, the calls cost more than they paid, and the pair is behind both. I added up the daily gaps between `CBOE-VXTH` and `SPY` in each year. The sum was +58 points in 2020 and +22 points in 2008. It was negative in 13 of the other 18 years, often by about 10 points. That pattern is what a fairly priced insurance looks like: a steady cost, and a rare large payment. Twenty years with one such payment can't say whether the price is fair.

So the pair is a stock book at two thirds of the risk, with a Sharpe ratio like that of stocks. Selling one kind of insurance to buy another added nothing that this sample can show.

## What it had to do without

- **Live history.** `CBOE-VXTH` launched in 2011, and Cboe back-tested its values before then. So 2008 is in the back-tested part.
- **Measured costs of the VIX calls.** The repo holds no VIX option chain, so the roll cost and the spread of `CBOE-VXTH` are estimates (`vix-option-quotes` under `wanted`).
- **More crashes.** The sample has two, and the pair's result depends on which kind comes next.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
