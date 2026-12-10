# Long-term Treasuries after a long-bond auction only

Draw `draw-1210160805`: a revise draw for a daily strategy in the bond market, on `tlt-auction-cycle`. This unit is a new trial in the family `tlt-post-auction` (`family: tlt-post-auction`), the root of `tlt-auction-cycle`'s family. It is the family's third trial. This thesis was written before any test.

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
