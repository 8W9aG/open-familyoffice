# Treasury curve carry with two daily equity rules, under hierarchical risk parity

Draw `draw-1216110233`: an explore draw for a daily portfolio in the bonds market. This thesis was written before any test.

The draw suggested `pead-sp100-sue`, `treasury-curve-carry` and `us-intl-dual-momentum-daily`, with `hrp` weighting. This portfolio holds exactly those three, with exactly that weighting. No registered portfolio holds `treasury-curve-carry` or `us-intl-dual-momentum-daily` yet, so the book is new.

- `treasury-curve-carry` (IEF and TLT, monthly) is the bond sleeve. It holds IEF and TLT in equal shares while the 10-year Treasury yield is above the 3-month bill rate, and bills otherwise.
- `us-intl-dual-momentum-daily` (IVV and EFA, daily) holds the better of IVV and EFA over 252 days while IVV's 252-day return is above 0, and bills otherwise.
- `pead-sp100-sue` (S&P 100 stocks, daily) holds the top 10 S&P 100 members by positive standardised unexpected earnings.

The portfolio's horizon is the finest of its members' horizons (`schedule.finest`), so it is daily.

## The claim

One Treasury duration sleeve and two daily equity sleeves, weighted by hierarchical risk parity over each sleeve's last 63 daily bars, give one book whose Sharpe ratio over cash is higher than each member's alone in the same run.

## The mechanism

- **The bond sleeve is a hedge for the equity sleeves.** Since about 2000, the returns of US Treasury bonds have had a negative covariance with stock returns. Campbell, Sunderam and Viceira (2017, `docs/literature/campbell-sunderam-viceira-bonds.md`) show the 10-year Treasury's CAPM beta near −0.2 from 2000 to 2015, after about +0.4 from 1980 to 2000. So a duration sleeve tends to gain when the equity sleeves lose.
- **HRP gives the bond sleeve a large share.** HRP splits the sleeves into clusters by correlation distance, and gives each half of a split weight in inverse proportion to its variance (López de Prado 2016, `docs/literature/hierarchical-risk-parity.md`). The two equity sleeves should form one cluster and the bond sleeve the other. The bond sleeve's variance is lower than that of the equity cluster, so it should take more than half the book on most days.
- **Each sleeve has its own source of return.** The bond sleeve earns the term premium while the curve slopes up (Fama and Bliss 1987; Koijen, Moskowitz, Pedersen and Vrugt 2018). Dual momentum earns the equity premium and leaves equities in long falls (Antonacci 2014). PEAD earns the drift after earnings surprises (Bernard and Thomas 1989).

With returns of low or negative correlation, the book's volatility is lower than the weighted mean of its sleeves' volatilities. If each sleeve has a positive excess return over cash, the book's Sharpe ratio over cash can be higher than each sleeve's alone.

Who loses: the counterparties of each member's edge, if it has one. These are holders of bills who don't take the term premium, investors who hold equities through long falls, and investors who react slowly to earnings news. The portfolio adds no edge of its own. It spreads the risk.

## The sources

- López de Prado (2016), for the weighting. Reviewed in `docs/literature/hierarchical-risk-parity.md`.
- Campbell, Sunderam and Viceira (2017), for the negative stock–bond covariance after 2000. Reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`.
- The members' sources, as their write-ups give them.

The spec has no `source`. The portfolio rests on the general argument for combining sleeves with low correlation, not on a dated rule from one source. So the backtest has no split at a source's date.

**A selection to declare.** The draw chose the three members, not I. But I know their results: `pead-sp100-sue` is a candidate (Sharpe +0.68 from 2011), `us-intl-dual-momentum-daily` is a candidate (Sharpe +0.51 from 2001), and `treasury-curve-carry` is rejected (Sharpe +0.24 from 2002). So this test is not out of sample.

## The dependency graph

No member's rule rests on an edge from the dependency graph, and this portfolio adds none. The registry has no research report (`docs/tickers/<TICKER>.md`) for IEF, TLT, IVV or EFA, so there is no section 4 to read. The thesis uses no edge.

## The exact rule

- Holdings: `treasury-curve-carry`, `us-intl-dual-momentum-daily` and `pead-sp100-sue`, each with the parameters of its registered spec.
- Weighting: `hrp` over each sleeve's last 63 daily book returns (one quarter), the window of `equities-daily-four-rules-hrp`. I chose it before any test, and I try no other window.
- A sleeve in bills has a spread of 0, so it gets weight 0, and the other sleeves share the book. `pead-sp100-sue` has no earnings data before 2011, so before then the book holds only the other two.
- Horizon: daily, the finest of the members' horizons.
- Venue, tax and benchmarks: as the harness sets them for a portfolio. These are Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above that of `us-intl-dual-momentum-daily` and `pead-sp100-sue` alone in the same run, with a maximum drawdown well below each equity sleeve's. The bond sleeve should hold more than half the book on most days.

The risk: `treasury-curve-carry` has a low Sharpe ratio, and 2022 was a year when stocks and bonds fell together. HRP gives that weak sleeve the largest share, and this can pull the book's excess return down more than the hedge lowers its volatility. The curve was inverted for much of 2022 to 2024, so the bond sleeve was mostly in bills then. That limits its loss, but it also removes the hedge.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.
