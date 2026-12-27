# Time-series momentum, long only and capped, on seven major currency pairs quoted both ways

Draw `draw-1209180356`: a revise draw for `time-series-momentum-long-capped-trend` (monthly), in the `time-series-momentum` family, with the market FX. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The capped long-only trend rule on seven major currency pairs quoted both ways, so that it can hold the dollar, earns above dollar bills.
- **Rule:** Each month, hold each of seven major pairs long if its 252-day return is positive, weighted by inverse volatility, capped at a third, else bills.
- **Result:** Return +1.6% a year against bills' +2.2% from 1997 to 2026, with a Sharpe ratio of −0.09 and a drawdown of 24%; rejected.

## What failed in `time-series-momentum-long-capped-trend`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-weekday-bar return is positive, weighted inverse to their volatility and scaled to a gross of 1, each capped at a third, with the rest in bills. It is rejected: its DSR is 0.882 over the family's 14 trials, under the level 0.95, and its mean excess over 1/N after costs and tax is negative. After 2009, the end of Moskowitz, Ooi and Pedersen's sample, its Sharpe ratio was 0.75 against the benchmark's 0.79.

Its only currency is EURUSD. The same rule on currencies alone, `time-series-momentum-long-capped-fx`, holds EURUSD, GBPUSD, AUDUSD and NZDUSD, and it is rejected with a Sharpe ratio of −0.22. Its write-up gives two causes:

- **It can't hold the dollar.** All four pairs are a foreign currency in dollars, so the long-only rule can only bet against the dollar. In the dollar's long rise after 2011, it sat in bills, and it earned +0.4% a year against bills' +1.8%.
- **Costs took 43% of its Sharpe ratio before costs,** over Carver's limit of a third.

That unit left out USDJPY, USDCAD and USDCHF on purpose, because with `side: long` holding them holds the dollar. This trial puts them back, so that the dollar's side of a trend is one that the book can hold.

## The claim

The capped long-only trend rule, on the seven major pairs quoted both ways, earns above dollar bills after costs, and beats `time-series-momentum-long-capped-fx`. When the dollar trends up, the pairs quoted in dollars fall out and the pairs that quote the dollar (USDJPY, USDCAD, USDCHF) come in, so the book holds the dollar against yen, Canadian dollars or francs in place of bills.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in each of their currency forwards, long and short. The usual story is slow-moving capital and under-reaction: central banks smooth rate paths, and hedgers and reserve managers trade for reasons other than return, so a currency's trend persists. They are who loses to it.

A long-only rule on pairs quoted one way keeps only one side of each trend. Quoting the dollar both ways gives the long-only rule both sides of the dollar's trend against yen, Canadian dollars and francs, and the foreign side against euros, pounds, Australian and New Zealand dollars. The cap at a third and the inverse-volatility weights stay, so no one pair can dominate the book.

Against it:

- Menkhoff, Sarno, Schmeling and Schrimpf find currency momentum mostly in minor currencies with high costs, not in majors.
- `fx-majors-tsmom` and its revisions, signed rules on the same seven pairs, are all rejected with negative Sharpe ratios. This rule differs from them only in that it never sells a pair: it holds the dollar against yen only through USDJPY, and the yen against the dollar never.
- Two held pairs can partly cancel. EURUSD and USDCHF held together are close to a euro-franc cross.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its data end in 2009, and it was published in 2012. The backtest splits at 2009.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", reviewed in `docs/literature/currency-momentum.md`: the case against.

## The exact rule

`time-series-momentum-long-capped-trend`'s rule, with its tickers changed to EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCAD and USDCHF. At the start of each month, those of the seven whose return over the last 252 weekday bars is above zero (`zero: 0`) are held long, weighted inverse to their 252-bar volatility and scaled to a gross of 1, each share capped at a third (`third: 0.3333`), with the rest in bills. Each held pair earns or pays its short-rate gap (#1081). `family: time-series-momentum`. The benchmark is the default: 1/N of the seven, held long.

## The result expected, and what refutes it

Expected: a mean excess over bills after costs above 0, a net Sharpe ratio above `time-series-momentum-long-capped-fx`'s −0.22, and a verdict of rejected, because the majors' trend was weak in `fx-majors-tsmom` and the family now counts many trials.

Refuted if the mean excess over bills after costs is 0 or less, or the net Sharpe ratio is at or below −0.22. The verdict passes only if the DSR, over the family's trials, is at the harness's level.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-fx-both`, on Yahoo's FX closes from 1997-12-02 to 2026-12-08 (7,557 periods), with idle cash at the three-month bill rate, each held pair's short-rate gap (#1081) and costs, before UK tax. The rule holds a pair only from its listing, so until the others list it holds USDJPY or bills.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.003 against the level 0.95, over the family's 19 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000126 a period, and the mean excess over cash is −0.000019 a period.

| Metric | This trial, net | 1/N of the seven, from each listing | Buy and hold (USDJPY only until the others list, #1184) | Bills |
| --- | --- | --- | --- | --- |
| A year | +1.5% | −0.7% | +4.5% | +2.2% |
| Volatility | 5.5% | | 10.3% | |
| Sharpe ratio | −0.09 | −0.42 | +0.27 | |
| Max drawdown | −23.6% | −41.0% | −33.3% | |

Mean gross exposure was 70.7%, and the book held some pair in 86.7% of periods. Turnover was 1.16% a rebalance. Costs came to 5.7% of capital and took 8% of the Sharpe ratio before costs, within Carver's limit of a third. The FX sibling's costs took 43%: with pairs quoted both ways, a pair that leaves the book is often replaced by its mirror, so the book stays invested and its cost is spread over more return.

**After the source (2009-12-31).** Before the split (3,145 periods), the Sharpe ratio was 0.45 against the benchmark's 0.22, but the mean excess over it was already −0.000012 a period. After the split (4,412 periods), it was 0.22 against 0.72, with a mean excess of −0.000208 a period. The edge did not hold after the source, and there was none to speak of before it.

**The thesis was refuted.** It named a mean excess over bills after costs of 0 or less as a refutation, and the book earned +1.5% a year against bills' +2.2%. Its Sharpe ratio, −0.09, is above `time-series-momentum-long-capped-fx`'s −0.22, and its costs fell from 43% to 8% of the Sharpe ratio before costs, but its sample starts in 1997 where the sibling's starts in 2005, so the two are not a like-for-like comparison. Holding the dollar through USDJPY, USDCAD and USDCHF kept the book out of bills, but the trend in the majors still gave nothing above bills. This agrees with Menkhoff, Sarno, Schmeling and Schrimpf, and with `fx-majors-tsmom` and its revisions.

**The family's trial count rose to 19.** The reruns of the family's members are committed with this trial, and they changed no verdict: every member was rejected before and stays rejected. On today's data, `time-series-momentum-long-capped-fx`'s rerun has a Sharpe ratio of −0.26, not the −0.22 its write-up gives and this thesis cites.

## What it did without

- **Minor and emerging currencies.** The only tradable pairs are the seven majors. Menkhoff, Sarno, Schmeling and Schrimpf find most currency momentum in minor currencies. The `wanted` entry for forward rates stays.
- **A full 1/N column before each listing.** The buy-and-hold column holds only USDJPY until the others list (#1184).
- **A way to net out crosses.** EURUSD and USDCHF held together are close to a euro-franc cross. The rule doesn't net them, and the grammar has no cross pairs.

## Literature issues opened

None. Its sources are reviewed already, in `docs/literature/time-series-momentum.md` and `docs/literature/currency-momentum.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.58% | +1.56% |
| Sharpe ratio, net | -0.089 | -0.092 |
| Maximum drawdown | -23.6% | -23.6% |
| Costs, of capital | 5.8% | 6.3% |
| Deflated Sharpe ratio | 0.001 | 0.001 |

The verdict does not change.
