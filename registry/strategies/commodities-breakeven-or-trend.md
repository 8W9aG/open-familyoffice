# Commodity ETFs while expected inflation or their own 3-month trend rises

Draw `draw-1204211755`: a revise draw of `commodities-breakeven-trend`, in the commodities market at a monthly horizon. This thesis was written before any test.

## In brief

- **Claim:** A commodity fund needs to leave only when expected inflation and its own 3-month trend both fall.
- **Rule:** Each month, hold each of DBA, DBB, DBE, GLD and SLV, a fifth each, while the 10-year breakeven rate has risen over 63 days or the fund's 63-day return is above zero, else bills.
- **Result:** Sharpe +0.26 against the benchmark's +0.33 from 2005 to 2026, with a drawdown of 57% against 55%; rejected.

## What failed in `commodities-breakeven-trend`

The family has two trials, and both are rejected.

- `commodities-breakeven-trend` held DBA, DBB, DBE, GLD and SLV in equal shares while the 10-year breakeven inflation rate had risen over 63 daily values, else bills. It stepped aside in late 2008, as designed. But it was in the market only about half the time, and the time out cost more return than the exits saved: a net Sharpe ratio of 0.35 against 1/N's 0.38 when first run.
- `commodities-breakeven-trend-confirmed` held each fund only while the breakeven rate had risen **and** the fund's own 252-day return was above 0. That cut the drawdown from 42.7% to 28.0%, but it made 5% in 2009 against the parent's 34%, because the funds' 12-month returns stayed below 0 for months after the 2008 fall. Its Sharpe ratio over bills fell from the parent's 0.19 to 0.08.

So both trials lost return by being out of the market too much, and the second one also by coming back too late. This revision addresses both: it leaves a fund only when **both** signals say to leave, and its trend signal is a fast one.

## The claim

A fund needs to leave the market only when expected inflation and its own price are both falling. So hold each fund while the breakeven rate has risen over 63 daily values **or** the fund's own return over 63 days is above 0. A fund that fails both tests leaves its fifth in bills. This holds the funds more of the time than either earlier trial, and comes back after a crash within about three months, so its net Sharpe ratio is above 1/N's.

## The mechanism

- In a crash driven by demand, such as late 2008, expected inflation and commodity prices fall together. Both signals are off, so the rule is out, as the parent was.
- In a rebound, prices rise before the 12-month return turns. A 3-month return turns within about three months, so the rule is back in much sooner than `commodities-breakeven-trend-confirmed`. The breakeven rate also turned up in early 2009, which brings it back sooner too.
- In a slide driven by supply, such as metals and farm prices in 2011 to 2016, the breakeven signal turned up often, but a falling fund's 3-month return was mostly below 0. With "or", the breakeven signal alone keeps the fund in, so this rule does not fix that slide. The claim is that the slide costs less than the time out of the market cost the two earlier trials.
- The ones who lose are the holders who sell commodities on one bad signal and buy back late.

## The sources

- Gorton and Rouwenhorst (2006), "Facts and Fantasies about Commodity Futures", reviewed in `docs/literature/commodity-futures-facts.md`: commodity futures pay off with inflation news. The family's `source`, with its sample end, 2004, and its publication, 2006, as the parent gives them.
- Moskowitz, Ooi and Pedersen (2012), time-series momentum: a futures contract's own past return predicts its next month's, for commodities too, and for lookbacks shorter than 12 months. Covered in `docs/literature/century-of-trend-following.md` and the registry's time-series momentum units.
- `commodities-breakeven-trend` and `commodities-breakeven-trend-confirmed`: the two earlier trials and their measured results.

## The exact rule

- Tickers: DBA, DBB, DBE, GLD and SLV, as in the parent.
- Horizon: monthly.
- Hold a fund while `difference(series(fred.T10YIE), lag(series(fred.T10YIE), window)) > $zero or return(price, trend) > $zero`, with `window: 63` and `trend: 63`.
- Sizing: equal weights, long, with `cap: 0.2`, so each fund held has a fifth of the book and a fund that fails both tests leaves its fifth in bills.
- Benchmark: 1/N of the five held long, as in the parent.
- Family: `commodities-breakeven-trend`. This is trial 3.

## The result expected, and what refutes it

Expected: in the market more than the parent's 53.6% of the time, a 2009 return near the parent's, and a net Sharpe ratio above the parent's and above 1/N's.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio, over the family's 3 trials, is below the harness's level.

## The result

Rejected. The test: `scripts/backtest.py commodities-breakeven-or-trend --family`, on Yahoo's daily prices from 2005-03-02 to 2026-12-03 (5,475 periods), with the breakeven rate from FRED's vintages, idle cash at the three-month bill rate and UK tax. The two earlier trials were rerun beside it, so all three are judged over the family's 3 trials. Sharpe ratios are a year's and over the bill rate.

| Metric | This revision, net | `commodities-breakeven-trend`, net | `commodities-breakeven-trend-confirmed`, net | 1/N of the five |
| --- | --- | --- | --- | --- |
| A year | +4.6% | +3.6% | +2.1% | +5.5% |
| Volatility | 12.7% | 12.4% | 8.8% | — |
| Sharpe ratio, over bills | +0.27 | +0.20 | +0.08 | +0.40 |
| Max drawdown | -57.0% | -42.7% | -28.0% | -58.7% |
| Deflated Sharpe ratio, 3 trials | 0.807 | 0.708 | 0.500 | — |
| Time in the market | 91.5% | 53.6% | 47.5% | — |

- The deflated Sharpe ratio, 0.807, is below the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over 1/N is -0.000259 a period. Costs came to 26.9% of capital.
- **After the source.** The whole backtest is after Gorton and Rouwenhorst's sample end, 2004. In that span the Sharpe ratio is 0.41 against the benchmark's 0.61, so the edge did not hold after the source.
- **The "or" did what the thesis said in 2008 and 2009.** In 2008 it lost 3%, against the parent's 20% and the revision's 19%: a fund's 3-month return turned negative fast in the autumn fall. In 2009 it made 35%, against the parent's 34% and the 12-month revision's 6%. It came back quickly, as expected.
- **The 2011 to 2016 slide cost it much more than it saved.** Its worst drawdown, -57.0%, ran from 2011-04-29 to 2016-01-15, the same span as the parent's, and is deeper than the parent's -42.7%. It lost 19% in 2013 and 18% in 2015. With "or", either signal kept a fund in, and in a long slide one of the two was often positive: the breakeven rate turned up, or a fund bounced for three months. It was in the market 91.5% of the time, so it was nearly 1/N with extra trading costs.
- Adding this trial lowers the earlier trials' deflated Sharpe ratios, to 0.708 and 0.500. Their verdicts do not change: both are still rejected.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's as a refutation, and 0.27 is below 0.40. Across the family's three trials, the breakeven rate's 63-day change did not time these five funds: with "and" the book is out too much and comes back late; with "or" it is in nearly always and has 1/N's drawdown with less return. The 2008 exit is real in all three, but one crash is too few to rest a rule on.

## What it did without

- **A separate inflation signal.** The breakeven rate moves with oil, so the rule is partly a trend rule on commodities.
- **Futures.** The ETFs carry their own fees and roll costs. The DB funds start in 2007, so the first years hold fewer funds.

## Literature issues opened

None. Gorton and Rouwenhorst (2006) is reviewed in `docs/literature/commodity-futures-facts.md`, and time-series momentum in `docs/literature/century-of-trend-following.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.33% | +4.39% |
| Sharpe ratio, net | +0.251 | +0.256 |
| Maximum drawdown | -57.2% | -57.2% |
| Costs, of capital | 30.7% | 27.6% |
| Deflated Sharpe ratio | 0.791 | 0.795 |

The verdict does not change.
