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
