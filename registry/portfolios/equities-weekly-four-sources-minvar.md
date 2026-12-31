## In brief

- **Claim:** Shrunk minimum variance over four weekly equity sleeves, each from its own data, beats its best member's Sharpe ratio of +0.72.
- **Rule:** Hold the attention, insider-buying, euro-rate EFA and REIT-lead IVV sleeves, with Ledoit-Wolf shrunk minimum-variance weights over 126 bars.
- **Result:** Sharpe +0.29 against buy-and-hold's +0.70 from 1962 to 2026, with a drawdown of 45% against 52%; candidate.

## The draw

Draw `draw-1213165309`: an explore draw for a portfolio in the equities market at the weekly horizon. Its suggested weighting is `shrunk_min_variance`. I wrote this thesis and committed it before any test.

No portfolio holds a weekly equities strategy yet. This portfolio is the first, so it starts a family of its own.

## The claim

A long-only shrunk minimum-variance portfolio has a higher Sharpe ratio over cash than its best member alone. Its four weekly equity strategies each read a different source of data.

## The mechanism

Each sleeve times or selects equities from its own data:

| Sleeve | What it holds | Its data |
| --- | --- | --- |
| `insider-open-market-buyers` | S&P 100 members whose insiders bought on the open market in the last 126 days | SEC Form 4 filings (`sec-insiders`) |
| `sp100-attention` | The ten S&P 100 members with the largest jump in Wikipedia page views | Wikipedia page views |
| `reits-lead-sp500-weekly` | IVV when VNQ beat IVV over the last 21 days, else bills | REIT and S&P 500 prices |
| `efa-euro-rate-easing` | EFA unless the euro area's three-month rate rose over six months, else bills | OECD euro interbank rate (FRED) |

The two S&P 100 sleeves are always in the market. The two ETF sleeves are in bills for part of the time. A sleeve in bills gets weight 0, so the other sleeves take its capital. When all four sleeves hold, minimum variance reads their covariance. EFA moves apart from the US stocks more than the US sleeves move apart from each other. So EFA should get some weight even though it has the most volatility.

Who loses: the members' own write-ups give their counterparties. The sellers to insiders trade against people who know more than they do (Lakonishok and Lee 2001). Investors who attend late pay for the attention jump (Da, Engelberg and Gao 2011). Investors who are slow to read the REIT lead lose to it (Hong, Torous and Valkanov 2007). The euro rate rule takes the graph's edge. The portfolio adds no premium of its own. Its claim is only that the four sleeves combine with less risk than the best of them.

## The sources

- The method sources are Ledoit and Wolf (2004) (`docs/literature/honey-shrunk-covariance.md`), Jagannathan and Ma (2003) (`docs/literature/jagannathan-ma-constraints.md`) and Clarke, de Silva and Thorley (2006) (`docs/literature/minimum-variance-us-equity.md`). They have no sample end that bears on this pool, so the spec sets no `source`.
- The members' write-ups give their own sources and dates.
- The last minimum-variance trials, `registry/portfolios/shrunk-min-variance.md` and `registry/portfolios/futures-weekly-three-families-minvar.md`. They found that minimum variance reads no means, so it gives the most capital to the quietest sleeve, even when that sleeve earns little.

## A selection to declare

I chose the sleeves with their results known on this same sample. Before I chose, I read the recorded Sharpe ratios over cash of the weekly strategies that trade equities or equity ETFs. The rule was: take one member of each family, the member with the highest recorded Sharpe ratio. I left out `narrative-dcf-sp100`, because it calls a language model and it is `live`. I left out `sp100-weekly-reversal`, because its Sharpe ratio is below 0. I left out `hyg-small-cap-calm`, because it holds HYG, a bond fund.

| Sleeve | Family | Sharpe over cash (own record) | Span |
| --- | --- | ---: | --- |
| `sp100-attention` | `sp100-attention` | +0.72 | 2016 to 2026 |
| `insider-open-market-buyers` | `insider-net-buyers` | +0.63 | 2008 to 2026 |
| `efa-euro-rate-easing` | (its own) | +0.36 | 2001 to 2026 |
| `reits-lead-sp500-weekly` | (its own) | +0.23 | 2004 to 2026 |

So this test is not out of sample, and the portfolio's DSR is too generous.

## What the dependency graph says

The tickers are about 150 S&P 100 members, IVV and EFA. EFA and IVV have no ticker report. `efa-euro-rate-easing` rests on the edge from `IR3TIB01EZM156N` to EFA (lag five months, negative sign) in the build as of 2020-01-01. The portfolio uses that edge only through that sleeve. It adds no edge of its own.

## The exact rule

- `weighting: shrunk_min_variance`, `window: 126`: the last 126 bars (about half a year of daily bars) of each sleeve's book returns. This is the Ledoit-Wolf shrinkage toward constant correlation, then long-only minimum variance.
- Members: `sp100-attention`, `insider-open-market-buyers`, `efa-euro-rate-easing`, `reits-lead-sp500-weekly`.
- A sleeve in bills has weight 0. If no sleeve has a position, the weights are equal.
- The harness's default venue, costs and tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.40 to +0.65, under the best member's +0.72. The four sleeves are long equities, so they correlate. Minimum variance will give much of the capital to the quieter sleeves. These are the two ETF sleeves, which are in bills for part of the time and earn the least. This is how the first `shrunk-min-variance` trial failed. The drawdown should be below the S&P 100 sleeves' 36% to 40%.

Refuted if the Sharpe ratio over cash is at or below +0.72, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, and it passes StepM and the excess after costs and tax.

## The test

`uv run python scripts/backtest_portfolios.py --pull --only equities-weekly-four-sources-minvar` filled the store. The background time limit stopped that run while it evaluated the portfolio. The same command without `--pull` then ran the portfolio and `1/N` of the same four sleeves through the harness, from 1962-01-03 to 2026-12-11 (16,345 daily periods). The record is `backtests/portfolios/equities-weekly-four-sources-minvar.json`. The record starts in 1962 because the buy-and-hold benchmark starts there. The sleeves hold bills until their data start, so the book is in the market for 35% of the periods.

The whole record:

| | Sharpe over cash (SE) | A year | Volatility | Max drawdown |
| --- | ---: | ---: | ---: | ---: |
| **This portfolio** | **+0.29** (0.12) | +7.2% | 10.6% | −44.7% |
| `1/N` of the same four | +0.32 (0.12) | +6.6% | 6.8% | −34.7% |
| Buy and hold | +0.70 (net Sharpe) | +16.8% | 17.3% | −51.6% |

The record's net Sharpe ratio, which the summary gives, is +0.31. The Sharpe ratio over cash is +0.29.

The same daily series, from the record, on the spans when the sleeves trade (Sharpe ratio over cash, annualised from daily returns):

| From | This portfolio | `sp100-attention` | `insider-open-market-buyers` | `efa-euro-rate-easing` | `reits-lead-sp500-weekly` | Buy and hold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2001-09-05 | +0.46 | +0.46 | +0.55 | +0.36 | +0.20 | +0.71 |
| 2008-12-09 | +0.51 | +0.54 | +0.66 | +0.30 | +0.27 | +0.90 |
| 2016-07-06 (all four trade) | +0.48 | +0.71 | +0.62 | +0.17 | +0.10 | +0.84 |

**Rerun after a data fix (#3904).** `sec-insiders` counted some trades twice. The sleeve `insider-open-market-buyers` reads it. On the corrected sums, the portfolio earns 7.20% a year, against 7.19% before the fix. The verdict is the same. The other numbers on this page are from the first run.

**Rerun on the corrected Form 4 history (2026-12-30, #4884).** #4868 removed false insider purchases, such as Alphabet's on 2017-02-01, and reran `insider-open-market-buyers`, but not this portfolio. This run is as of the same time as the earlier record. The sleeve now differs from the strategy's own record on 42 of 4,532 days by more than 0.02 points, against 299 before. It differs from the earlier sleeve by that much on 262 days, by at most 0.3 points a day, in 2009, 2010, 2016 to 2018 and 2022. The other three sleeves are the same on every day. No check changes its result, and the claim is still refuted.

| | Before | After |
| --- | ---: | ---: |
| Verdict | candidate | candidate |
| Return a year, net | +7.01% | +7.03% |
| Sharpe ratio, net | +0.294 | +0.296 |
| Maximum drawdown | −44.8% | −44.8% |
| Deflated Sharpe ratio | 0.991 | 0.991 |
| Sharpe ratio over cash since 2016-07-06, when all four trade | +0.44 | +0.45 |

On that last span, `sp100-attention` alone has +0.67. On the whole record, the portfolio has +0.27 over cash and `1/N` of the same four has +0.31. The mean weights change by at most 0.03 points. The numbers below are from the first run.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 0.994** against 0.95, over 1 trial) and position (35% mean gross exposure) passed. **StepM** failed: it doesn't reject zero alpha at a family-wise error of 10%. The **excess after costs and tax** failed: the mean excess over buy and hold is **−0.000361** a period. The book doesn't qualify for the shared pool (exposure null p = 0.873). Warnings: survivorship (on 2008-12-03 only 79 of the S&P 100's members have prices here), a lower tail exponent of 1.77 ± 0.06 (#455). Costs take 8% of the Sharpe ratio before costs.

**The weights.** The mean weights were 28.6% on `insider-open-market-buyers`, 26.8% on `reits-lead-sp500-weekly`, 24.0% on `efa-euro-rate-easing` and 20.5% on `sp100-attention`. Each period's return came from `insider-open-market-buyers` (0.000101), `efa-euro-rate-easing` (0.000081), `sp100-attention` (0.000077) and `reits-lead-sp500-weekly` (0.000060). The `#596` climb chose only `sp100-attention`. No other sleeve raised the pool score after it: the best, `insider-open-market-buyers`, raised it by 0.000023 ± 0.000017, under one standard error away from 0.

## Did the thesis hold?

**No. The claim is refuted.** On the span when all four sleeves trade, the book's Sharpe ratio over cash was +0.48. The best member, `sp100-attention`, had +0.71 on the same span. On the whole record, the book had +0.29 and `1/N` of the same four had +0.32. So minimum variance did not beat equal weights either. The Sharpe ratio is inside the range of +0.40 to +0.65 that the thesis expected.

The thesis expected minimum variance to give much of the capital to the two quiet ETF sleeves. That was true only in part. The weights were nearly equal, but the two ETF sleeves still took about half of the capital. From 2016 they earned Sharpe ratios of only +0.17 and +0.10. The four sleeves are all long equities, so their covariance is mostly one market factor (the book's market beta is 0.41, with 35% gross). There was little to diversify, and the weak sleeves diluted the strong ones. This is the same failure as the first `shrunk-min-variance` trial: a rule that reads no means can't tell a quiet sleeve that earns little from a quiet sleeve that earns much.

The drawdown was not below the S&P 100 sleeves' drawdowns, as the thesis expected. It was 44.7% from 2001, larger than any member's (34% to 40%). This run did not measure why. One possible cause: the weights read only the last 126 days, so they can lag a fast rise in correlation, as in 2008.

The spec sets no `source`, so no `after the source` check applies. `efa-euro-rate-easing`'s own record reports its graph edge after 2020.

The sleeves were chosen by their own records on this sample (above). So the candidate label is more generous than the evidence.

## What it had to do without

- **A sleeve that is not long equities.** The weekly equities families are all long-only. No weekly short leg or market-neutral rule had a positive Sharpe ratio: `sp100-weekly-reversal`, the only one, has a negative Sharpe ratio.
- **Delisted S&P 100 members.** The two S&P 100 sleeves choose from a survivor-biased universe (#830), so they and this book are flattered.
- **A common span.** `sp100-attention` starts in 2016, when Wikipedia's page views start. Before that, the book holds three sleeves or fewer.

## Literature issues opened

None. The method sources are reviewed in `docs/literature/` (`honey-shrunk-covariance.md`, `jagannathan-ma-constraints.md`, `minimum-variance-us-equity.md`), and the members' write-ups cover their own sources.
