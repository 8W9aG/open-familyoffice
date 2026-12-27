# Time-series momentum, long only and capped, on four currencies against the dollar

Draw `draw-1204023810`: a revise draw for `time-series-momentum-long-capped` (monthly), in the `time-series-momentum` family, with the market FX. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Trend timing of four currencies against the dollar, long only and capped at a third each, earns above dollar bills.
- **Rule:** Each month, hold each of EURUSD, GBPUSD, AUDUSD and NZDUSD long if its 252-day return is positive, weighted by inverse volatility, capped at a third, else bills.
- **Result:** Sharpe -0.27 against 1/N's -0.26 from 2004 to 2026, with a drawdown of 22% against 43%; rejected.

## What failed in `time-series-momentum-long-capped`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-weekday-bar return is positive, weighted inverse to their volatility and scaled to a gross of 1, with each share capped at a third and the rest in bills. Under decision rule version 6 (#1562) it is rejected:

- **Its DSR over the excess over bills is 0.948,** under the level 0.95. Much of its Sharpe ratio of 0.88 was the bill rate it held when the cap bound, and the bill rate no longer counts as skill.
- **StepM doesn't reject a zero alpha,** and its mean excess over 1/N after costs and tax is negative.

So the cap cut the drawdown, but the book's return above bills was too small to pass. The draw asks for the same rule in FX.

## The claim

In currencies, the capped long-only trend rule earns above dollar bills. Each of the four pairs quoted as a foreign currency in dollars (EURUSD, GBPUSD, AUDUSD, NZDUSD) is held long only while it trends up, so the book holds a foreign currency, and earns its short rate, only while that currency gains on the dollar. When it doesn't, the book sits in dollar bills.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in each of their currency forwards. The usual story is slow-moving capital and under-reaction: central banks smooth rate paths and hedgers move slowly, so a currency's trend persists. The long side of a currency trend is also the side that usually earns the higher short rate, since currencies that gain often do so with rising rates. The loser is the hedger or reserve manager who trades for reasons other than return.

In the cross-asset unit, the bill rate earned most of what the cap held back. Here the held position itself earns a short-rate gap (#1081), and sitting out is the dollar side of the same trade. So the test asks whether the trend's timing of the dollar adds anything above bills.

Against it: Menkhoff, Sarno, Schmeling and Schrimpf find currency momentum mostly in minor currencies with high costs, not in majors. `fx-majors-tsmom` and its revisions, signed rules on seven majors, are all rejected with negative Sharpe ratios.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its data end in 2009, and it was published in 2012. The backtest splits at 2009.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", reviewed in `docs/literature/currency-momentum.md`: the case against.

## The exact rule

`time-series-momentum-long-capped`'s rule, with only its tickers changed to EURUSD, GBPUSD, AUDUSD and NZDUSD. Each month, those of the four whose return over the last 252 weekday bars is positive are held long, weighted inverse to their 252-bar volatility and scaled to a gross of 1, each share capped at a third (`third: 0.3333`), with the rest in bills. Each held pair earns or pays its short-rate gap. `family: time-series-momentum`. The benchmark is the default: 1/N of the four, held long. The pairs quoted the other way (USDJPY, USDCAD, USDCHF) are left out, because with `side: long` holding them would hold the dollar, and the grammar can't invert a quote.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 on the excess over bills, a maximum drawdown no deeper than 1/N's, and a verdict of rejected, because the majors' trend was weak in `fx-majors-tsmom` and the family now counts many trials.

Refuted if the mean excess over bills after costs is 0 or less, or the drawdown is deeper than 1/N's. The verdict passes only if the DSR, over the family's trials, is at the harness's level.

## The result

The test: `scripts/backtest.py time-series-momentum-long-capped-fx`, on Yahoo's FX closes from 2005-01-04 to 2026-12-03 (5,703 periods), with idle cash at the three-month bill rate, each held pair's short-rate gap (#1081) and costs, before UK tax.

**Two runs, both trials.** The first spec copied `time-series-momentum-long-capped`'s rule as it is, with no `when`. Its time in market was 1.0 and its return was within 0.02% a year of buy and hold (+0.8% a year, Sharpe −0.07, drawdown −31.1%). That showed that `side: long` holds every ticker whatever its score's sign (`interpreter._sides`), so the parent unit holds all six assets every month, not only those in an uptrend. The spec now has `when: return > $zero`, as `time-series-momentum-long-nofut` has, so that it tests the rule this thesis states. The numbers below are from that second run. The parent units' gap is #1870.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.003 against the level 0.95, over the family's 12 trials. StepM doesn't reject a zero alpha. The mean excess over 1/N after costs and tax is −0.000025 a period, and the mean excess over cash is −0.000048 a period.

| Metric | This unit, net | 1/N of the four, from each listing | Buy and hold (EURUSD, GBPUSD, NZDUSD, #1184) | Bills |
| --- | --- | --- | --- | --- |
| A year | +0.4% | −0.9% | +0.8% | +1.8% |
| Volatility | 5.7% | | 9.0% | |
| Sharpe ratio | −0.22 | −0.06 | −0.07 | |
| Max drawdown | −23.4% | −44.1% | −31.1% | |

Mean gross exposure was 54.5%, and the book held some currency in 72% of periods. Costs came to 9.6% of capital and took 43% of the Sharpe ratio before costs, over Carver's limit of a third.

**After the source (2009-12-31).** Before the split (1,296 periods), the mean excess over 1/N was −0.000095 a period. After it (4,407 periods), it was −0.000004. The edge was not there on either side.

**The thesis was refuted.** It named a mean excess over bills after costs of 0 or less as a refutation, and the book earned +0.4% a year against bills' +1.8%. Only the drawdown part held: −23.4% against 1/N's −44.1%, because the book sat in bills for much of the dollar's rise. As Menkhoff, Sarno, Schmeling and Schrimpf predict, the majors' 12-month trend gave nothing to time, and the monthly turnover made the result worse. This agrees with `fx-majors-tsmom` and its revisions.

**The family's trial count rose to 12.** The reruns changed no verdict: every member was rejected before and stays rejected.

## What it did without

- **The pairs quoted the other way.** USDJPY, USDCAD and USDCHF are left out, because with `side: long` holding them would hold the dollar. The grammar can't invert a quote, so the yen, the Canadian dollar and the Swiss franc are not in the book.
- **Minor and emerging currencies,** where Menkhoff et al. find most currency momentum. No free daily source with their short rates is registered.
- **Clean early EURUSD data.** Yahoo's EURUSD has moves of up to 17% a day in 2008, which the bad-tick check marks.

## Literature issues opened

None. Both sources are reviewed already: `docs/literature/time-series-momentum.md` and `docs/literature/currency-momentum.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.22% | +0.21% |
| Sharpe ratio, net | -0.269 | -0.271 |
| Maximum drawdown | -22.3% | -22.5% |
| Costs, of capital | 2.7% | 3.0% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
