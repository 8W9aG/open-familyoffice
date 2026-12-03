# Long-term Treasuries short before a long-bond auction and long after it

Draw `draw-1203023344`: a revise draw for a daily strategy in the bond market, on `tlt-post-auction`. This unit is a new trial in that family (`family: tlt-post-auction`). This thesis was written before any test.

## What failed in the unit it revises

`tlt-post-auction` holds TLT from the close of each 10-year, 20-year and 30-year auction day for the 5 calendar days after it, and bills otherwise. It was a candidate, but a weak one. Its mean excess over TLT held was below 0, after the paper's sample too. It was in TLT only 30% of the time. And it was long only, so it did not trade the other half of the paper's finding: the fall in prices in the days before an auction. Its write-up names that gap ("No pre-auction short").

## The claim

The paper's finding is a cycle: prices fall in the days before an auction and recover in the days after it. A rule that is short TLT in the days before each long-bond auction, and long TLT in the days after it, as `tlt-post-auction` is, earns more per unit of risk than TLT bought and held, and more than `tlt-post-auction`.

## The mechanism

An auction is a large, known supply of new bonds on a known day. Primary dealers must bid in it, and they have little capital to hold the new bonds. So in the days before it, they sell or short the bonds already outstanding, to make room and to hedge. That pushes prices down before the auction. After it, end investors buy the new bonds from the dealers over some days, and the price recovers. The pressure is there even though everyone knows the date, because the dealers' capital is limited and investors who could take the other side are slow to come in. A short before the auction takes the side of the dealers' selling, and is paid by whoever buys from them then. The Treasury loses too, because it sells at the low price.

## The sources

- Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of Financial Studies 26(8), 1891–1912. The authors' copy states: "Our sample spans from January 1980 to June 2008". So the sample end is 2008-06-30. The journal gives the online date as 17 June 2013, so `published` is 2013-06-17. The paper states that "the yield of the on-the-run 5-/10-year notes increases by 2.67/1.57 basis points during the 5 days before auctions, and decreases by 2.74/2.00 basis points in the 5 days after". The pre-auction rise in yield is about as large as the post-auction fall, so the short leg should earn about what the long leg earns. These dates and quotes are those that `tlt-post-auction` read from the paper.
- `tlt-post-auction`: the unit this revises. Its long leg stays the same here.

## The exact rule

- Ticker traded: TLT. Benchmark: TLT bought and held (`benchmark: TLT`).
- Events: `macro-calendar`'s `auction.note-10y`, `auction.bond-20y` and `auction.bond-30y`, reopenings included, each at its competitive close in ET. An auction is known from 17:00 ET on its announcement's day, which is usually some days before it. So the rule sees a coming auction only once it is announced. A late announcement gives a shorter short window, not a look ahead.
- Horizon: daily. The rule acts at 00:00 ET of each day d, fills at d's close and holds to the next close.
- **Long** (the post window, the same as `tlt-post-auction`): for any of the three keys, `before(auction, 24 hours)` (an auction closes on day d) or `after(auction, 132 hours)` (one closed in the 5 calendar days before d).
- **Short** (the pre window, new): for any of the three keys, `before(auction, 132 hours)` (an auction closes in the next 5 calendar days, d included), and the post window is not true. So the auction day itself and the days after an auction stay long, also when the next auction is near, as when a 10-year auction on Tuesday or Wednesday comes before a 30-year auction on Thursday.
- Otherwise: bills.
- In the spec: `score: difference(post, pre)` with `pre` gated by `not post`, so the score is +1, −1 or 0. `sizing: {weights: equal, side: sign}`: +1 is long TLT, −1 short, 0 not held, so bills.
- Parameters: `lead_hours: 24` and `trail_hours: 132`, as in `tlt-post-auction`, and `pre_hours: 132`, the paper's 5 days before put in calendar hours, the mirror of the post window. None was searched.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's and above `tlt-post-auction`'s (+0.20), with a mean excess over TLT above 0, and a deflated Sharpe ratio above the harness's level with the family's two trials counted.

Refuted if the net Sharpe ratio is at or below `tlt-post-auction`'s, which means the short leg loses money or adds only noise, or at or below TLT's, or if the deflated Sharpe ratio is below the level. A short leg that loses after June 2008 while it earned before it means the pre-auction fall was arbitraged away after the paper. TLT's drift up to 2020 works against any short, so the short leg could lose on drift even with the auction pressure there.
