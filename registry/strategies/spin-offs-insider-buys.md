# Spin-offs whose insiders buy

Draw `draw-1218073921`: a revision draw for a monthly strategy in the equities market, revising `spin-offs-smallest-8`. This thesis is committed before any test.

## The claim

Of the spincos that `spin-offs` holds, those whose insiders bought shares on the open market in the last six months earn more than the whole cohort. An insider's purchase marks a spinco that the forced sellers priced below its value, so the spin-off premium is in these spincos, not in the smallest ones.

## What failed before

The family has three members. `spin-offs` is a *candidate*, and the other two are *rejected*.

- `spin-offs` holds every spinco from 30 to 1,095 days after its distribution, in equal shares. It earns 11.2% a year at a Sharpe ratio of 0.47, against 1/N's 11.4% and 0.47, from 2001 to 2026. Its loading on the market is 0.97, and on SMB 0.52. Its alpha is 3.4% a year (FF5 and momentum), with a standard error of 4.1%.
- `spin-offs-capped-2y` holds each spinco from 60 to 730 days, capped at 20%. It earns 8.7% a year, at a Sharpe ratio of 0.43.
- `spin-offs-smallest-8` holds the eight spincos of lowest market value. It earns 3.6% a year at a Sharpe ratio of 0.23, with a drawdown of 83%, from 2009 to 2026. Its SMB loading rose to 0.72, and its alpha fell to −4.7% a year (standard error 5.1%).

So the spincos' own size is not the signal. The smallest spincos added small-stock risk and no alpha, as Cusatis, Miles and Woolridge (1993) found: size and relative size were not significant in their regression. This revision keeps `spin-offs`'s window and drops the size rank. It chooses spincos by the signal that Greenblatt calls "for me, the most important area": what the insiders do with their own money.

## The mechanism

Holders of the parent get spinco shares that they did not choose, and index funds and funds with a size limit must sell them. These holders sell whatever the price. A spinco's officers and directors know its business better than these sellers. When they buy shares on the open market with their own money, they say that the price is below the value. So a purchase marks the spincos that the forced selling pushed furthest below their value. The forced sellers lose to the insiders and to whoever buys beside them.

Greenblatt (1997, chapter 3) reads the Form 10 first for the insiders' stakes and incentive plans. The Form 10 text is not in a dataset here. An open-market purchase on Form 4 is the dated signal of the same incentive that a rule can read. Lakonishok and Lee (2001) found that insiders' purchases predict returns and their sales do not, and that the effect is largest in small firms. Most spincos are small, so the effect should be strong here.

A spinco that bidders take over later, the source of the excess in Cusatis, Miles and Woolridge (1993), may also have insiders who buy before the bid. So this rule may hold some of the spincos that the takeover story credits. It can't tell the two stories apart.

## The sources

- Greenblatt, J. (1997). *You Can Be a Stock Market Genius*, chapter 3 (reviewed in `docs/literature/stock-market-genius.md`). The insiders' stake is the first thing to read in a spin-off. The book states no sample end. It was published in 1997. All of this test's data is after 1997, so all of it is out of sample. This is the main source.
- Lakonishok, J. and Lee, I. (2001). Are insider trades informative? *Review of Financial Studies* 14(1), 79–111. It is the source of `insider-open-market-buyers`, whose spec gives its sample end as 1995 and its publication as 2001. It has no page in `docs/literature/` yet: #910 covers it.
- Cusatis, P. J., Miles, J. A. and Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. *Journal of Financial Economics* 33(3), 293–311 (reviewed in `docs/literature/spinoff-returns.md`). Its sample ends in 1988, and it was published in 1993.

## What the dependency graph says

The dependency graph has no edge for any spinco: `registry/graphs/all.json` names no `SPINCO-` series. The ticker reports in `docs/tickers/SPINCO-*.md` say in section 4 that the latest build has no usable edge. So this thesis uses no edge.

## The exact rule

- Tickers: the same 92 spincos as `spin-offs-smallest-8`. Each gets a `sec-insiders` source with its CIK, which its ticker id gives.
- Datasets: `sec-edgar` / `spin-offs`.
- Horizon: `monthly`.
- Parameters: `entry_days: 30`, `exit_days: 1095`, `window: 126`, `zero: 0`.
- Condition (`when`): `since(distribution) >= entry_days and since(distribution) <= exit_days and sum(insider(buys), window) > zero`. A spinco qualifies when it is in `spin-offs`'s window and its insiders bought any shares on the open market (Form 4, code P) over its last 126 daily bars, whatever they sold.
- Score: `price`, which no rule here ranks on, since there is no `top`.
- Sizing: `weights: equal`, `side: long`. It holds every qualifying spinco in equal shares. When none qualify, the capital earns the bill rate.
- Benchmark: the default, buy-and-hold and 1/N of the 92 spincos.

The window of 126 bars and the purchase test with no size are `insider-open-market-buyers`'s, so neither is fitted here.

## The result expected, and what refutes it

Expected: a Sharpe ratio above `spin-offs`'s 0.47 and 1/N's, a positive mean excess after costs and tax, and a positive alpha with a loading on SMB no higher than `spin-offs`'s 0.52.

Refuted: if the Sharpe ratio is at or below `spin-offs`'s 0.47, or if the mean excess after costs and tax is at or below zero. A higher return with alpha no higher than `spin-offs`'s 3.4% a year refutes the mechanism but not the return.
