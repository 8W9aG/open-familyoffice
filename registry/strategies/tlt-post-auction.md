# Long-term Treasuries in the days after a long-bond auction

Draw `draw-1203000555`: an explore draw for a daily strategy in the bond market. This thesis was written before any test.

## The claim

Treasury prices fall in the days before a Treasury auction and recover in the days after it. So hold TLT, the iShares 20+ year Treasury bond ETF, from the close of the day of each 10-year note, 20-year bond and 30-year bond auction through the next four trading days, and three-month bills otherwise. The rule earns more per unit of risk than TLT bought and held.

## The mechanism

An auction is a large, known supply of new bonds on a known day. Primary dealers must bid in it, and they have little capital to hold the new bonds. So in the days before it, they sell or short the bonds that are already outstanding, to make room and to hedge. That pushes prices down, and the yield up, before the auction. After the auction, end investors buy the new bonds from the dealers over some days, and the price recovers. The price pressure is there even though everyone knows the date: the dealers' capital is limited, and investors who could take the other side are slow to come in. The ones who lose are the Treasury, which sells at the low price, and investors who buy or sell bonds on a fixed schedule without regard to the auction calendar.

## The sources

- Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of Financial Studies 26(8), 1891–1912. The authors' copy (personal.lse.ac.uk/loud/Shocks.pdf) states: "Our sample spans from January 1980 to June 2008". So the sample end is 2008-06-30. The journal page gives the issue as August 2013 and the online date as 17 June 2013, so `published` is 2013-06-17. The paper states that "the yield of the on-the-run 5-/10-year notes increases by 2.67/1.57 basis points during the 5 days before auctions, and decreases by 2.74/2.00 basis points in the 5 days after", and that the 5-day return after a 10-year auction is 23.84 bp higher than the 5-day return before it (t = 1.78). Its own strategy is long/short across maturities around the 2-year auction. This unit is a long-only timing rule on long bonds, which is my adaptation, not theirs.
- `treasury-month-end-tlt` and `fomc-pre-window-tlt`: earlier calendar rules on TLT, which time other known dates.

## The exact rule

- Ticker traded: TLT. Benchmark: TLT bought and held (`benchmark: TLT`).
- Events: `macro-calendar`'s `auction.note-10y`, `auction.bond-20y` and `auction.bond-30y`, each auction at its competitive close in ET (13:00 is usual), known from its announcement day. A reopening counts with its first issue, so reopenings count as auctions.
- Horizon: daily. The rule acts at 00:00 ET of each day d and fills at d's close, then holds to the next close (`registry/README.md`, *When a rule acts*).
- Hold TLT on day d when, for any of the three keys:
  - `before(auction, 24 hours)`: an auction closes on day d itself. The fill is at d's close, after the auction, so the first day held is the auction's close to the next close.
  - or `after(auction, 132 hours)`: an auction closed in the last 132 hours, 5.5 calendar days. From 00:00 ET, an auction at 13:00 ET is 11 hours back the next day, so this holds for the 5 calendar days after the auction day. With a weekend in them, that is about four trading days, so with the auction day about five fills: the paper's 5-day post-auction window.
- Otherwise: bills.
- The parameters are `lead_hours: 24` and `trail_hours: 132`. They come from the paper's 5-day window, put in calendar hours. They were not searched. The window is calendar time, not trading days, because the grammar counts hours, so a holiday shortens it.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, because the rule is in TLT in the recovery and out of it in the pre-auction sell-off. The rule is in TLT roughly half the days, as the 10- and 30-year auctions come in the second week of the month and the 20-year in the third.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level. The source's sample ends in June 2008, so the span after it is out of sample. If the edge held only before mid-2008, it was arbitraged away after publication.
