# Commodity ETFs while expected inflation or their own 3-month trend rises

Draw `draw-1204211755`: a revise draw of `commodities-breakeven-trend`, in the commodities market at a monthly horizon. This thesis was written before any test.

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
