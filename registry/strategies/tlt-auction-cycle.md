# Long-term Treasuries short before a long-bond auction and long after it

Draw `draw-1203023344`: a revise draw for a daily strategy in the bond market, on `tlt-post-auction`. This unit is a new trial in that family (`family: tlt-post-auction`). This thesis was written before any test.

## In brief

- **Claim:** Long-term Treasuries fall before a long-bond auction and rise after it, so short before and long after.
- **Rule:** Hold TLT long on the auction day and the five days after a 10-year, 20-year or 30-year auction, short in the five days before one, else bills.
- **Result:** Sharpe +0.18 against TLT's +0.14 from 2002 to 2026, with a drawdown of 49% against 49%, under decision rule version 6 (#1562); rejected.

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

## The result

**Candidate**, but the thesis is refuted. Run on 2002-07-31 to 2026-12-02, 6,125 daily periods, from TLT's first bar. It is the family's second trial, and `tlt-post-auction`'s record was rerun to count both: its DSR moves from 0.978 to 0.974, and its verdict does not change.

| Metric | This unit, net | `tlt-post-auction`, net | TLT bought and held |
| --- | --- | --- | --- |
| A year | +3.0% | +3.1% | +2.9% |
| Volatility | 9.2% | 8.2% | 14.2% |
| Sharpe ratio | +0.18 | +0.20 | +0.14 |
| Max drawdown | -49.2% | -38.3% | -48.9% |

- The deflated Sharpe ratio is 0.959 over the family's 2 trials, just above the level of 0.95. StepM rejects zero alpha at a family-wise error of 10%. So the harness labels it a candidate.
- Its mean excess over TLT held is -0.000017 a period after costs, so the "excess after costs and tax" check fails, as it did for `tlt-post-auction`. The result is before tax: the tax rules here don't cover shorts. Shorts pay the default borrow fee of 0.20% a year.
- It is in the market 39% of the days, against 30% for `tlt-post-auction`. So the short window adds only about 9% of the days. Most days before an auction fall in the post window of an earlier auction, or come before the auction is announced.
- Costs take 21% of its Sharpe ratio before costs, within Carver's limit of a third. The turnover is 19% a rebalance, about twice `tlt-post-auction`'s. Its beta to TLT is 0.25.
- **After the source** (Lou, Yan and Zhang 2013, split at the sample end, 2008-06-30). Before the split, 1,490 periods: Sharpe ratio +1.14 against TLT's +0.63 (`tlt-post-auction`: +1.50). After it, 4,635 periods: +0.26 against TLT's +0.19 (`tlt-post-auction`: +0.27). The mean excess over TLT is below 0 on both sides.

The thesis is refuted by its own test: the net Sharpe ratio, +0.18, is below `tlt-post-auction`'s +0.20. The short leg lost money both before and after the paper's sample end. It lowers the Sharpe ratio in each half and makes the worst drawdown 11 points deeper. In TLT, the fall before an auction did not pay for a short over 2002–2026. One reason is TLT's drift up to 2020, which a short pays. Another is that TLT holds mostly off-the-run bonds of 20 years and more, so it feels little of the dealers' selling of the auctioned note. The harness's candidate label comes from the long leg that this unit shares with `tlt-post-auction`, not from the new leg. `tlt-post-auction` stays the better member of the family.

## What it had to do without

- **TLT, not the on-the-run note.** As in `tlt-post-auction`: the paper measures the auctioned security, and TLT gets the auction pressure only through the curve.
- **Announcement times.** An auction is known only from its announcement day, at 17:00 ET as the dataset assumes. So the short window is often shorter than 5 days, and the rule never shorts before the announcement. That is correct for a live rule, but it means that the test covers fewer pre-auction days than the paper's.
- **A calendar-hour window**, as in `tlt-post-auction`: a weekend or a holiday in the 5 days gives fewer trading days.
- **Post wins over pre.** On a day in the post window of one auction and the pre window of the next, the rule is long. The 10-year and 30-year auctions are often in one week, so this rule removes many short days. It was set before the test, so that the long leg stays exactly as `tlt-post-auction` has it.
- **No tax on shorts.** The tax rules here don't cover shorts, so the result is before tax.

## Literature issues opened

None. #1376 already covers Lou, Yan and Zhang (2013), the only source.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/tlt-auction-cycle.json`) has a DSR of 0.799, against 0.959 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.
