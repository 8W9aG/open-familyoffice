# Intraday momentum in cotton, cocoa and lean hog futures into the close

Draw `draw-1210094757`: explore, futures, hourly. The draw suggested CT, HE, CC, MGC and 6E. MGC and 6E already have hourly units (`precious-metals-overnight-mgc`, `euro-futures-us-hours`), and no unit reads CT, CC or HE on hourly bars, so this unit takes those three.

## The claim

The return of ICE cotton (CT), ICE cocoa (CC) and CME lean hog (HE) futures from the previous session's last close to the close of the first hourly bar of the next session predicts the sign of their return in the last hour of that session. Hold each future long after a rise and short after a fall, in that hour only, and bills otherwise. The book earns more than bills after costs.

## The mechanism

Gao, Han, Li and Zhou (2018) find that SPY's return from the previous close to 10:00 predicts its last half-hour, and that the prediction comes "largely" from the close to the open. They give two causes. Traders who rebalance late in the day, such as hedgers who must hold a position by the settlement, trade in the direction of the news that came out overnight. And informed traders who learn late trade in the same direction near the close. These three futures have short day sessions, with a long break: HE trades 09:30 to 14:05 New York time, CC 04:45 to 13:30, and CT 21:00 to 14:20 the next day. So news from the break, such as USDA reports, weather and West African crop news, arrives at the open, and the commercial hedgers who trade these contracts (packers, merchants, grinders) often trade near the settlement. If they trade in the direction of the morning's move, the last hour continues it. The losers are hedgers who must trade at the settlement whatever the price, and liquidity takers on the other side of that flow.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Sample end 31 December 2013, published 2018 (`docs/literature/market-intraday-momentum.md`). The main source. It tests SPY and ten ETFs, not futures, so this unit carries its rule to a market that it did not test.
- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. Published 2021. It reports intraday momentum across more than 60 futures markets. Its review is queued in #1070, so its sample end isn't given here.

## Related units

- `energy-futures-intraday-momentum` (CL, HO, NG) and `treasury-futures-intraday-momentum` (ZN, ZB) took the rest-of-day signal into the settlement hour. Both were rejected, and the energy unit's signal predicted nothing before costs.
- `commodity-etf-intraday-momentum` took Gao et al.'s first-bar signal on GLD, SLV and USO.

No unit tests intraday momentum on agricultural or livestock futures, whose sessions are short and whose overnight break is long. That is the difference that this unit tests: Gao et al. find the signal is in the overnight gap, and these futures have a true overnight gap, as SPY has, while energy and Treasury futures trade nearly all day.

## What the dependency graph says

CT, CC and HE are not members of the dependency graph (`registry/graphs/all.json`, built 2026-12-08, 282 members), and none of them has a research report in `docs/tickers/`. So the graph gives no edge into them, and this rule uses no edge.

## The exact rule

- Tickers: CT, CC and HE, Yahoo's continuous front-month futures, hourly bars.
- Horizon: hourly.
- Signal: `gap(hours: 5, hold: 24)`: ln(the close of the first bar after a break of at least 5 hours / the close of the last bar before it). The daily breaks are about 6.7 hours (CT), 15 hours (CC) and 19 hours (HE), so the break is each day's close, and the signal is Gao et al.'s first-period return, from the last close to the first bar's close. With `hold: 24`, the value stays for the rest of the session: the longest session, CT's, has about 18 bars.
- Gate: `clock(America/New_York) >= 11.75 and < 12.75`. A rule that acts at a bar's start t fills at that bar's close and holds to the close of the next bar (#1235). On a grid of bars that start on the hour, the rule acts at 12:00, fills at 13:00 and holds the 13:00 bar, which ends at the close for CC (13:30) and one hour or less before the close for CT (14:20) and HE (14:05). On a grid that starts at the session's open (:30 for HE, :45 for CC), it acts at 12:30 or 11:45, and holds the session's last bar. On every grid, it acts once a day and never holds over the break.
- Sizing: `side: sign`, equal weights: each future is held long when its signal is above 0 and short when below, a third of the book each.
- Benchmark: the default, 1/N of CT, CC and HE bought and held.
- Parameters: `break_hours: 5`, `hold: 24`, `entry_start: 11.75`, `entry_end: 12.75`. They are set by the session times, not by the data, and no other value is tried.
- Source: Gao et al. (2018), `sample_end: 2013-12-31`, `published: 2018`. Yahoo's hourly bars start about 730 days ago, so the whole test is after the source.

## The result expected, and what refutes it

Expected: a positive mean signed return in the held hour before costs, with the held hour in the direction of the gap more often than not.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule makes a round trip in each future each day. The registry has no quoted spread for CT, CC or HE, so the harness charges a range estimate (#1175), which may overstate the cost: one tick is about 1.5 bp of CT, 1 to 2 bp of CC and about 3 bp of HE. If costs decide it, the sign before costs is the part of the claim that the data can speak to, and the write-up reports it. Yahoo keeps about 730 days of hourly bars, so the test has little power (#1360).
