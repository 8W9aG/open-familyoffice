# Long-term Treasuries after a long-bond auction only

Draw `draw-1210160805`: a revise draw for a daily strategy in the bond market, on `tlt-auction-cycle`. This unit is a new trial in the family `tlt-post-auction` (`family: tlt-post-auction`), the root of `tlt-auction-cycle`'s family. It is the family's third trial. This thesis was written before any test.

## In brief

- **Claim:** Long-term Treasuries rise in the days after a 20-year or 30-year bond auction, more than after a 10-year note auction.
- **Rule:** Hold TLT on the day of a 20-year or 30-year bond auction and the five calendar days after it, else bills.
- **Result:** Sharpe +0.02 against TLT's +0.15 from 2002 to 2026, with a drawdown of 37% against 49%; rejected.

## What failed in the units it revises

- `tlt-post-auction` holds TLT for the auction day and the 5 calendar days after each 10-year, 20-year and 30-year auction. Under decision rule version 6 it is rejected: Sharpe +0.20 against TLT's +0.14, a DSR of 0.823, and a mean excess over TLT below 0. Its edge after the paper's sample end is small (+0.27 against +0.19).
- `tlt-auction-cycle` adds a short in the 5 days before each auction. The short lost money before and after the paper's sample end, and lowered the Sharpe ratio to +0.18. It is rejected.
- Both write-ups name the same gap: TLT holds bonds of 20 years and more, so it feels little of the price pressure from a 10-year note auction. The 10-year auctions are a large part of both rules' days in the market, so they add days with little or no auction pressure on TLT.

## The claim

The price pressure of an auction is largest in the security that is auctioned and in bonds close to it in maturity (Lou, Yan and Zhang 2013). TLT holds bonds of 20 years and more, which is where the 20-year and 30-year bonds are. So a rule that holds TLT only after a 20-year or 30-year bond auction, and not after a 10-year note auction, earns more per day in the market than `tlt-post-auction`, and has a higher Sharpe ratio than it and than TLT bought and held.

## The mechanism

An auction is a large, known supply of new bonds on a known day. Primary dealers must bid in it and have little capital to hold the new bonds, so they sell or short outstanding bonds of a similar maturity before it, to make room and to hedge. After the auction, end investors buy the new bonds from the dealers over some days, and prices of the auctioned security and its near substitutes recover. The dealers hedge with bonds of a similar duration. So a 30-year auction presses on the bonds that TLT holds, and a 10-year auction presses mostly on the 7- to 10-year sector. The ones who lose are the Treasury, which sells at the low price, and investors who trade long bonds on a fixed schedule without regard to the auction calendar.

## The sources

- Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of Financial Studies 26(8), 1891–1912. Sample end 2008-06-30 ("Our sample spans from January 1980 to June 2008"); published online 2013-06-17. These dates are those that `tlt-post-auction` read from the paper. The paper measures the on-the-run security of each auction. This unit's choice to keep only the auctions in TLT's maturity range is my adaptation, not the paper's rule.
- `tlt-post-auction` and `tlt-auction-cycle`: the family's earlier trials, whose write-ups this revision answers.

## What the dependency graph says

There is no research report for TLT (`docs/tickers/TLT.md` does not exist), and the graph's members are price and macro series, not event calendars. The rule uses only the auction calendar and no graph edge, so it neither agrees nor disagrees with an edge.

## The exact rule

- Ticker traded: TLT. Benchmark: TLT bought and held (`benchmark: TLT`).
- Events: `macro-calendar`'s `auction.bond-20y` and `auction.bond-30y`, reopenings included, each at its competitive close in ET, known from its announcement day. The 10-year note auctions (`auction.note-10y`) are dropped.
- Horizon: daily. The rule acts at 00:00 ET of each day d, fills at d's close and holds to the next close.
- Hold TLT on day d when, for either key, `before(auction, 24 hours)` (an auction closes on day d) or `after(auction, 132 hours)` (one closed in the 5 calendar days before d). Otherwise hold bills. No short.
- Parameters: `lead_hours: 24` and `trail_hours: 132`, the same as `tlt-post-auction`. None was searched. The only change from `tlt-post-auction` is the removal of the 10-year key.
- The 20-year bond exists only from May 2020, so before then the rule reads only the 30-year auctions.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `tlt-post-auction`'s +0.20 and above TLT's +0.14, with fewer days in the market (about 20% against 30%) and a higher mean return a day in the market. A deflated Sharpe ratio, over the excess over bills with the family's three trials counted, above the harness's level.

Refuted if the net Sharpe ratio is at or below `tlt-post-auction`'s, which means the 10-year auction days carried as much of the edge as the long-bond auction days. Also refuted if the deflated Sharpe ratio is below the level. If it beats `tlt-post-auction` only before 2008-06-30, the edge was arbitraged away after the paper's sample.

## The result

**Rejected**, and the thesis is refuted. Run on 2002-08-01 to 2026-12-09, 6,129 daily periods, from TLT's first bar. It is the family's third trial. The family was rerun to count three trials (`scripts/backtest.py tlt-long-bond-post-auction --family`): `tlt-post-auction` and `tlt-auction-cycle` stay rejected.

| Metric | This unit, net | `tlt-post-auction`, net | TLT bought and held |
| --- | --- | --- | --- |
| A year | +1.7% | +3.1% | +2.9% |
| Volatility | 7.1% | 8.2% | 14.2% |
| Sharpe ratio | +0.02 | +0.20 | +0.15 |
| Max drawdown | -36.9% | -38.3% | -48.9% |

- The deflated Sharpe ratio is 0.379 over the family's 3 trials, far below the level of 0.95. StepM does not reject zero alpha at a family-wise error of 10%.
- Its mean excess over TLT held is -0.000058 a period after costs and UK tax, so the "excess after costs and tax" check fails.
- It is in TLT 23% of the days, against 30% for `tlt-post-auction`. On the days it holds TLT, its mean return is 0.0042% a period, 0.0017% below TLT's, and the exposure null puts it at a p-value of 0.64: its days in TLT are no better than random days of the same number.
- Costs take 9% of its Sharpe ratio before costs. The turnover is 8% a rebalance. Its beta to TLT is 0.25.
- **After the source** (Lou, Yan and Zhang 2013, split at the sample end, 2008-06-30). Before the split, 1,489 periods: Sharpe ratio +1.68 against TLT's +0.62. After it, 4,640 periods: +0.22 against TLT's +0.20. The mean excess over TLT is below 0 on both sides. The lead before mid-2008 is mostly gone after it, as in `tlt-post-auction`.

The thesis is refuted by its own test: the net Sharpe ratio, +0.02, is far below `tlt-post-auction`'s +0.20 and below TLT's. So the days after a 10-year note auction carried at least as much of the family's return in TLT as the days after a long-bond auction. The maturity-match argument does not hold in TLT: the 10-year and 30-year auctions are often in one week, and the curve moves together, so a 10-year auction's pressure reaches TLT too. Removing the 10-year days removed return, not noise. `tlt-post-auction` stays the best member of the family, and it is rejected too. With three trials and no member passing, the auction calendar in TLT after 2008 looks like a weak or absent edge.

A first run of this spec was wrong and is a trial in the ledger: its `score` was the boolean window with `side: long` and equal weights, so it held TLT every day (time in market 100%, the same result as TLT). The spec was then fixed to `score: price` gated by `when`, as `tlt-post-auction` has it. The rule did not change, only how the spec says it.

## What it had to do without

- **TLT, not the on-the-run 30-year bond.** The paper measures the auctioned security. TLT holds bonds of 20 years and more, mostly off-the-run.
- **A calendar-hour window**, as in `tlt-post-auction`: a weekend or a holiday in the 5 days gives fewer trading days.
- **The 20-year bond** exists only from May 2020, so before then the rule reads only the 30-year auctions, about one a month or fewer.
- **A shorter-maturity ETF for the 10-year auctions.** A rule that holds IEF after a 10-year auction and TLT after a long-bond auction would test the maturity match directly. That needs a score for each ticker from a different event key, which this trial did not try.

## Literature issues opened

None. #1376 already covers Lou, Yan and Zhang (2013), the only source.
