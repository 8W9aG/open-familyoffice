# Time-series momentum across 39 country equity funds, long or bills

Draw `draw-1211200849`: a revise draw for `time-series-momentum-etf` (monthly, equities). It is a new trial in the `time-series-momentum` family, and every earlier member stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Each country equity fund's own 12-month return predicts its next month, so holding only funds that trend up beats holding all of them.
- **Rule:** Each month, hold each of 39 country funds long if its 252-day return is positive, weighted by inverse volatility with a 5% cap, else bills.
- **Result:** Sharpe +0.30 against 1/N's +0.22 from 1997 to 2026, with a drawdown of 31% against 63%; rejected.

## What failed in `time-series-momentum-etf`

`time-series-momentum-etf` holds SPY, TLT, GLD, USO, EURUSD and BTC-USD long or short on the sign of each one's 252-bar return. It is rejected:

- **Its shorts lost.** Over 1994 to 2026, most of its six assets rose, so a short on a negative 12-month return paid when the trend reversed. Its worst drawdown, from early 2009 to April 2013, came when the trends of 2008 turned.
- **Costs took 35% of its Sharpe ratio,** over the third that its own thesis allowed.
- **It trailed 1/N** of the same six, which holds BTC-USD from 2014.
- **Six assets give little breadth.** One leg's reversal moves the whole book.

The family's long-or-bills revisions removed the shorts, but each kept a small universe. `time-series-momentum-equity-excess` held five US and broad equity funds. It lost to less spread across assets, and in each of the three equity bear markets it lost more than its parent. No member has tested the rule across many national equity markets, whose trends are less correlated than those of SPY, QQQ and IWM.

## The claim

Each country fund's own 12-month return predicts the sign of its next month's return. So a book that holds each of the 39 registered single-country funds only while its 252-bar return is above zero, and holds bills in its place otherwise, earns a higher Sharpe ratio than holding all 39 in equal weights, with a smaller drawdown.

## The mechanism

National markets trend because news about a country's economy, policy and currency reaches prices slowly. Investors under-react at first, then over-react late (Moskowitz, Ooi and Pedersen 2012). Country markets diverge more than US funds do: Japan, Brazil, Greece and Turkey had their bear markets in different years. So at a given time some country trends are up and some are down, and the rule's exposure follows how many trends are up. In a global bear market, such as 2008 or 2022, most of the 39 fall below zero, and the book moves into bills. The ones who lose to it are holders who sell late, after a country's fall is in the news, and buy back late.

Long or bills, not long or short, addresses the parent's failed shorts. The 5% cap on each fund makes each fund a slot of its own. When only a few funds trend up, the book doesn't concentrate in them, but holds bills for the rest.

## The sources

- **Main source:** Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Their 58 futures include equity index futures of several countries. The family's specs give its sample end as 2009 and its publication as 2012.
- Georgopoulou and Wang (2017), "The Trend Is Your Friend: Time-Series Momentum Strategies across Equity and Commodity Markets", Review of Finance 21(4). Its abstract reports a time-series momentum effect across developed and emerging markets from 1969 to 2015, and says that it captures a large part of international mutual funds' performance, mostly in its long side. Not yet reviewed: #2731.
- Asness, Moskowitz and Pedersen (2013), the source of `country-etf-momentum-12-1`, which tests the cross-sectional rule on the same 39 funds. That unit is rejected (Sharpe +0.28 against 1/N's +0.30). This unit asks a different question: whether each fund's own trend, not its rank among the others, predicts it.

## What the dependency graph says

The rule uses no edge from the graph. It rests on each fund's own past return. The one country fund with a research report, `docs/tickers/EIDO.md` (section 4), says the latest build has no usable edge for EIDO, and that its daily returns show no autocorrelation at lags 1, 5 and 21. A monthly trend over 252 bars is a slower effect than those lags measure, so the report neither supports nor refutes the claim.

## The exact rule

- Tickers: the 39 single-country funds of `country-etf-momentum-12-1`.
- At the start of each month, each fund is held long if its price return over the last 252 weekday bars is above zero.
- Weights are inverse to each held fund's volatility over the last 63 bars, scaled to a gross of 1, with each fund capped at 5% (about two equal slots of the 39). The rest earns bills.
- Parameters: `lookback: 252`, `vol_window: 63`, `max_weight: 0.05`. These are the parent's lookback and volatility window. The cap is the only new parameter, and it is set before the test.
- Benchmark: the default, 1/N of the same 39 funds.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's, with a maximum drawdown well under 1/N's (about 63% in `country-etf-momentum-12-1`'s run), and costs under a third of the Sharpe ratio before costs. A pass of the deflated Sharpe ratio is not likely, because the family has more than twenty trials.

Refuted if the net Sharpe ratio is at or below 1/N's on the same span, or the maximum drawdown is not smaller than 1/N's.

## The result

The test: `scripts/backtest.py time-series-momentum-countries`, on Yahoo Finance daily bars of the 39 funds from 1997-04-02 to 2026-12-10 (7,471 periods). Each fund enters when its series starts: 15 funds trade from 1997, and the other 24 join later. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** Three gating checks failed. The deflated Sharpe ratio is 0.284 against the level 0.95, over the family's 23 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000119 a period. The look-ahead oracle, position, UK tax and trading speed passed.

| Metric | Strategy, net | 1/N of the 39 | Buy and hold (the 15 funds listed on the first day, #1184) |
| --- | --- | --- | --- |
| A year | +5.1% | +4.8% | +6.9% |
| Volatility | 11.6% | | 20.7% |
| Sharpe ratio | +0.30 | +0.22 | +0.32 |
| Max drawdown | −30.8% | −62.9% | −61.9% |

The mean gross exposure was 64%, and the book held some fund 96% of the time. Costs took 10% of the Sharpe ratio before costs, well inside Carver's third. The beta to the benchmark was 0.42, and to the US market 0.36. In the Carhart model, the alpha was −1.2% a year (standard error 1.6%), with a momentum loading of +0.18 (standard error 0.01).

**The thesis held on its own test, but the unit adds no return.** The net Sharpe ratio (+0.30) is above 1/N's (+0.22), and the maximum drawdown (−30.8%) is half of 1/N's (−62.9%). So neither refutation applies. But the gain is in risk, not return. The book earned +5.1% a year against 1/N's +4.8% at a little over half of 1/N's volatility, and its arithmetic mean a period is below 1/N's, so the excess check fails. Its Carhart alpha isn't different from zero: the momentum loading and a beta near 0.4 explain its return.

Against the parent, on its record rerun with this PR's 23 trials, the change did little. The parent's net Sharpe ratio is now +0.29, its drawdown −29.0%, and its costs 7% of its Sharpe ratio before costs. The 35% that its write-up and this thesis cite came from an earlier run of the harness. So the parent's costs were no longer a failure to fix, and this unit's Sharpe ratio (+0.30) and drawdown (−30.8%) are about the same as the parent's. Country equity funds alone have no bond, gold or currency leg to earn in an equity bear market.

**After the source.** In the 4,261 periods after Moskowitz, Ooi and Pedersen's sample end (2009-12-31), the Sharpe ratio, from returns not in excess of bills, was +0.23 against the benchmark's +0.39, with a mean excess of −0.016% a period. Before it, the Sharpe ratio was +0.92 against the benchmark's +0.48. So the edge did not hold after the source's date. Most of its result comes from 1997 to 2009, which holds two global bear markets in which the rule moved into bills.

## What it did without

- **A long history.** The iShares country funds start in 1996, and 24 of the 39 start later. The first years run on 15 markets only.
- **Index futures.** Moskowitz, Ooi and Pedersen trade equity index futures, which cost less and have no fund fee. The funds carry their fees and pay their dividends, which the price return in the signal leaves out.
- **Tax on a loss carried forward.** The UK tax rules apply as the harness sets them. They don't change the verdict.

## Datasets wanted

- **MSCI country index total returns** (paid), already wanted by `country-etf-momentum-12-1`. They give monthly returns from about 1970, which would test the rule over Georgopoulou and Wang's span and over the bear markets of 1973 to 1974 and 1990.

## Literature issues opened

- Georgopoulou and Wang (2017), "The Trend Is Your Friend" (#2731).
