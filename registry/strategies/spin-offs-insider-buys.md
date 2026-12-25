# Spin-offs whose insiders buy

Draw `draw-1218073921`: a revision draw for a monthly strategy in the equities market, revising `spin-offs-smallest-8`. This thesis is committed before any test.

## In brief

- **Claim:** The spin-off premium is in the spincos whose insiders buy their own shares after the forced selling.
- **Rule:** Hold each spinco from 30 to 1,095 days after its distribution while its insiders bought on the open market in the last 126 days, in equal shares.
- **Result:** Sharpe +0.27 against buy-and-hold's +0.39 from 2006 to 2026, with a drawdown of 67% against 59%; rejected.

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

## The result

The test: `scripts/backtest.py spin-offs-insider-buys`, on the 92 spincos' daily closes, the `sec-edgar/spin-offs` distribution dates, and each spinco's daily Form 4 sums from `sec-insiders`, from 2006-08-02 to 2026-12-17 (5,127 periods). The run starts in 2006 because the SEC's Form 4 data sets start then. So it loses the spin-offs of 2001 to 2005 that `spin-offs` holds. This PR adds a `sec-insiders` source to each of the 92 spincos, and uploads the 89 series that the Modal Volume did not have. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs.

**Rerun after a data fix (#3904).** `sec-insiders` counted some trades twice. The numbers here are from the rerun on the corrected sums, at the same date. Before the fix, the rule earned 4.5% a year at a Sharpe ratio of 0.25, with a drawdown of 71.7%. The verdict is the same.

**Verdict label: rejected.** The look-ahead oracle and position (mean gross exposure 90%) passed. Trading speed is within Carver's limit: costs take 20% of the Sharpe ratio before costs. Four checks failed:

- **Deflated Sharpe ratio:** 0.840 against 0.95, over the family's 4 trials.
- **StepM** does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the mean excess over buy-and-hold is −0.000022 a period, and the excess over SPY is −0.000091.
- **Maximum drawdown:** 64.3%, over the cap of 50%. At the benchmark's volatility it is 56.6%.

| Metric | This rule, net | Buy and hold | 1/N | `spin-offs`, net, 2001 to 2026 |
| --- | --- | --- | --- | --- |
| A year | +5.7% | +8.4% | +6.7% | +11.3% |
| Volatility | 31.2% | 26.5% | | 30.0% |
| Sharpe ratio | +0.29 | +0.39 | +0.33 | +0.47 |
| Max drawdown | −64.3% | −58.5% | −58.2% | −59.7% |

The factor fits (daily):

| | This rule (FF5 and momentum) | `spin-offs` (FF5 and momentum) |
| --- | --- | --- |
| Alpha a year | −1.1% (standard error 4.8%) | +3.4% (4.1%) |
| Market | 0.90 | 0.98 |
| SMB | 0.35 | 0.52 |
| HML | 0.26 | 0.19 |
| Momentum | −0.18 | −0.07 |

All of the span is after Greenblatt's book (1997), so the `after the source` check reads the whole run: a Sharpe ratio of 0.35 against the benchmark's 0.45 a period, with a mean excess of −0.000043 a period.

**Did the thesis hold? No.** Both refutations happened. The Sharpe ratio, 0.29, is far below `spin-offs`'s 0.47, and below buy-and-hold and 1/N of the same spincos over the same span. The mean excess after costs and tax is below zero. The rule did lower the SMB loading, from 0.52 to 0.35, as the thesis wanted. But its alpha fell below zero, and it loads −0.18 on momentum. So the spincos whose insiders bought were spincos whose prices had fallen. The insiders bought into losers, and the losers kept losing: insiders' purchases did not mark the spincos that the forced selling had pushed below their value. With the size rank of `spin-offs-smallest-8`, this is the second signal that Greenblatt names that does not pick better spincos than the whole cohort. So far the family's return is the market and small-stock beta of the cohort.

## What it did without

- **The Form 10's insider stakes and incentive plans.** Greenblatt reads the stakes and plans in the Form 10, which no dataset here holds. An open-market purchase is a later and rarer signal of the same incentive. It needs a dataset of the Form 10 text.
- **Who bought.** `sec-insiders` sums each day's Form 4 trades, so it can't tell an officer's purchase from a director's or a 10% holder's, or a routine buyer from an opportunistic one. `sec-insider-owners` keeps each owner, and a later trial could read only officers' purchases.
- **Form 4 data before 2006.** The SEC's data sets start in 2006, so the run loses five years of spin-offs.
- **The delisted spincos that neither price source keeps (#231).**

## Literature issues opened

None. Greenblatt (1997) and Cusatis, Miles and Woolridge (1993) are reviewed in `docs/literature/stock-market-genius.md` and `docs/literature/spinoff-returns.md`. Lakonishok and Lee (2001) is open as #910.
