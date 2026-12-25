# 30-year Treasury futures short before long-bond auctions and long after them

Draw `draw-1222002511`: an explore draw for an hourly strategy in the futures market. Its suggestions include `ZB`. I wrote this thesis before any test.

## In brief

- **Claim:** 30-year Treasury futures (`ZB`) fall in the three hours before a long-end Treasury auction and rise in the three hours after it.
- **Rule:** Hold `ZB` short from 10:00 to 13:00 ET and long from 13:00 to 16:00 ET on 10-, 20- and 30-year auction days, else bills.
- **Result:** Sharpe −1.32 and +0.6% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 4.7%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py zb-auction-intraday-pressure`, on Yahoo Finance hourly bars of `ZB=F` from 2024-07-14 to 2026-12-21 (13,980 hourly periods), with idle cash earning the three-month bill rate (`DTB3`).

**Verdict: rejected.** The deflated Sharpe ratio is 0.023 against the 0.95 threshold over 1 trial. StepM does not reject zero alpha at the 10% family-wise error rate. Monthly Sharpe over bills trails the cash benchmark by −0.3064 (one-sided p = 0.8680 over 30 months), and mean excess return is −0.000006 a period.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | ---: | ---: |
| Total return | +1.7% | +10.6% |
| Return a year | +0.7% | +4.2% |
| Volatility | 2.7% | 0.2% |
| Sharpe ratio | −1.28 | — |
| Sortino ratio | −1.90 | — |
| Max drawdown | −4.6% | 0.0% |

The book held a position in 522 of 13,980 hours (3.73% of the time), covering 87 long-end Treasury auctions. In-market return averaged −0.011% per held hour (in-market Sharpe −0.062, PSR 0.081, null p = 1.000), so it does not qualify for the shared pool.

**After the source:** 13,680 of the 13,980 periods fall after Fleming, Liu and Nguyen's sample end of 2024-07-31. Over that post-sample span, the strategy posted a Sharpe of +0.28 against bills' +23.56, with a mean excess return of −0.001% a period. The edge did not hold after the source's sample end.

**The thesis did not hold.** Both net Sharpe (−1.28) and DSR (0.023) trigger the pre-test refutation criteria. A diagnostic outside the harness over the 87 auctions in the Yahoo window shows why:

- **Pre-auction short (10:00 to 13:00 ET):** mean gross return −0.39 bps (t = −0.12).
- **Post-auction long (13:00 to 16:00 ET):** mean gross return +1.66 bps (t = +0.42).

Combined gross return averages +1.27 bps per auction day, indistinguishable from zero. Total trading costs reached 9.6% of capital, taking 84% of the gross Sharpe ratio. Those costs average about 11 bps per auction day across three fills under `ZB`'s range-estimated spread. Even before costs, the 2024–2026 auction-window signal on `ZB` is too small to separate from noise.

## What it did without

- **Long hourly history:** Yahoo Finance provides only about 730 days of hourly bars (87 long-end auctions). The test therefore has low statistical power and covers no major crisis window.
- **Quoted spreads:** `ZB` has no quoted spread in the registry, so the harness estimates spreads from each bar's high-low range.
- **Clean single-contract rolls:** Yahoo's continuous front-month `ZB=F` stays on the expiring contract into its thin delivery month and mixes contracts near each quarterly roll.
- **Short tax rules:** the harness does not model tax on short futures positions, so net results are before tax.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/zb-auction-intraday-pressure.yaml`:

- **`databento-cme`** (Databento, paid, medium impact): hourly and minute bars plus quoted bid/ask spreads of single `ZB` contracts back to 2010. That enables a multi-decade test across hundreds of auctions with real spreads and clean rolls.

## Literature issues

Both cited sources already have open literature issues in this repository, so this experiment opened no new literature issue:

- `#1810`: Fleming, Liu and Nguyen (2026), "Intraday Price Pressure and Order Flow Around U.S. Treasury Auctions".
- `#1376`: Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets".
