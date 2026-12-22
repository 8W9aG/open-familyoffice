# 30-year Treasury futures short before long-bond auctions and long after them

Draw `draw-1222002511`: an explore draw for an hourly strategy in the futures market. Its suggestions include `ZB`. I wrote this thesis before any test.

## The claim

On each 10-year note, 20-year bond and 30-year bond auction day, CBOT 30-year Treasury bond futures (`ZB`) fall before the 13:00 ET auction close. After the 13:00 ET close, `ZB` rises back. A book that holds `ZB` short from 10:00 to 13:00 ET, long from 13:00 to 16:00 ET and three-month bills otherwise earns more than bills.

## The mechanism

Primary dealers must absorb the share of each Treasury auction that end investors do not buy. Dealers have limited balance-sheet capacity, so they hedge and make room before the auction by selling or shorting long-duration Treasuries and Treasury futures. That pre-auction supply pushes yields up and `ZB` prices down. After the results come out just after 13:00 ET, dealers distribute the new bonds to end investors and cover their hedges. Yields fall back and `ZB` prices recover.

Dealers and liquidity-seeking participants who must transact on auction day pay this temporary price concession. A trader who takes the opposite side earns the concession and bears the risk of macro news inside the six-hour window.

## The sources

- **Fleming, Liu and Nguyen (2026),** "Intraday Price Pressure and Order Flow Around U.S. Treasury Auctions", Federal Reserve Bank of New York Staff Report 1188, published March 2026 (revised October 2026), tracked in open literature issue #1810. Their interdealer GovPX and BrokerTec sample runs from 25 January 1991 to **2024-07-31** (sample end) across 1,684 auctions. In the 180 minutes before the auction close, yields rise across maturities. In the 180 minutes after the results, yields fall back. Price pressure is largest in the 30-year bond, above 17 basis points in the full sample, and smaller but still present after 2014.
- **Lou, Yan and Zhang (2013),** tracked in open literature issue #1376, document a multi-day auction cycle around Treasury issuance. Fleming, Liu and Nguyen show that the six-hour intraday window captures a large share of that pressure even after 2014.
- **Prior project work in bonds:** `tlt-auction-intraday-pressure` tested the same intraday cycle on the bond ETF `TLT` and received a rejected verdict. `TLT` hourly bars start at `:30` ET, which forces the rule to skip the 12:30 to 13:30 ET hour. `ZB` hourly bars start on the hour (`:00` ET). That lets the rule hold the exact 180-minute pre-auction and 180-minute post-auction windows with one flip at 13:00 ET.

Yahoo Finance keeps about 730 days of hourly bars for `ZB=F`, starting near December 2024. The entire backtest therefore falls after the source's sample end of 2024-07-31.

## What the dependency graph says

Section 4 of `docs/tickers/ZB.md` reports that the latest dependency-graph build has no usable edge for `ZB`. This draw's suggestions also list no edge for `ZB`. This thesis rests on scheduled auction supply rather than a graph edge, so the rule uses no edge from the graph.

## The exact rule

- **Ticker:** `ZB` (CBOT 30-year US Treasury Bond futures, Yahoo Finance continuous front-month hourly bars `ZB=F`).
- **Horizon:** `hourly`.
- **Events:** `macro-calendar` series `auction.note-10y`, `auction.bond-20y` and `auction.bond-30y` (reopenings included), stamped at the competitive close, normally 13:00 ET. Treasury announces each auction days in advance.
- **Timing:** Yahoo stamps `ZB=F` hourly bars on the hour in New York time. The rule acts at the start of each bar, fills at that bar's close and holds to the next bar's close.
  - **Short (10:00 to 13:00 ET):** an auction close is more than `short_to` (1) hour and at most `short_from` (4) hours after the bar's start. On a 13:00 ET auction, that selects the 09:00, 10:00 and 11:00 ET bars. Those bars fill at 10:00, 11:00 and 12:00 ET and hold until 13:00 ET.
  - **Long (13:00 to 16:00 ET):** an auction close is at most `long_lead` (1) hour after the bar's start or at most `long_trail` (2) hours before it. On a 13:00 ET auction, that selects the 12:00, 13:00 and 14:00 ET bars. Those bars fill at 13:00, 14:00 and 15:00 ET and hold until 16:00 ET.
  - **Otherwise:** flat in three-month US Treasury bills.
- **Score:** long condition minus short condition.
- **Sizing:** `weights: equal`, `side: sign`, gross 1.
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`).
- **Parameters:** `short_from: 4`, `short_to: 1`, `long_lead: 1`, `long_trail: 2`, fixed from the 180-minute windows and `ZB`'s hourly bar grid.

## The result expected, and what refutes it

- **Expected:** a positive mean return on auction days before costs, with `ZB` falling from 10:00 to 13:00 ET and rising from 13:00 to 16:00 ET. Net Sharpe may be modest because `ZB` has no quoted spread in the registry, so the harness estimates its spread from bar ranges. Yahoo's 730-day window also holds only about 72 long-end auctions.
- **Refuted:** a net Sharpe ratio at or below bills' Sharpe ratio, or a deflated Sharpe ratio below the harness threshold of 0.95. A negative mean return before costs across the auction windows also refutes the claim.
