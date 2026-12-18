# Long Treasuries for two days after a 10- or 30-year auction that dealers had to absorb

Draw: `draw-1218173628` (explore, bonds, hourly). A second trial in the `tlt-dealer-heavy-auction-hourly` family.

## Why a second trial

`tlt-dealer-heavy-auction-hourly` reads the 10-year, 20-year and 30-year auctions. The 20-year bond came back only in May 2020, and its mean over eight auctions has a value only from December 2020. A rule with a branch that has no value can't act, so that run starts on 2020-12-21. It lost the years from 2008, when the auction data first give the dealers' share. This trial drops the 20-year term, and changes nothing else. It is chosen because of where the data start, not because of the first run's result. But I saw that result first, so it counts as a trial in the family.

## The claim

As `tlt-dealer-heavy-auction-hourly`'s thesis says: after a 10-year note or 30-year bond auction in which primary dealers took a larger share of the competitive award than usual, `TLT` earns more in the next 48 hours than bills. A rule that holds `TLT` only then beats bills after costs and tax.

## The mechanism and the sources

The same as the first trial's thesis: Lou, Yan and Zhang (2013), whose sample ends on 2008-06-30 and who were published online on 2013-06-17 (#1376). Dealers absorb new supply at the auction and sell it on over the following days, so the price recovers. The recovery should be largest when dealers took the most. The dependency graph has no usable edge into `TLT` (`docs/tickers/TLT.md`, data through 2026-12-16), so the thesis uses none.

## The exact rule

- Ticker: `TLT`, with hourly bars from `alpha-vantage-intraday`. Horizon: `hourly`. Benchmark: cash (`DTB3`).
- For each of `note-10y` and `bond-30y`: the result is out in the last `hold_hours` = 48 hours, and the dealers' share of that auction is above its mean over the last `auctions` = 8 auctions of the same term, itself included.
- Hold `TLT` long while either condition holds, else bills.
- The dealers' share is in the data from May 2008, so the rule can act from about early 2009. That is after the source's sample end, so the whole run is out of sample.

## The result expected, and what refutes it

Expected: the rule holds `TLT` about 12 times a year for two sessions each, about 9% of the time. Refuted if the net return a year is not above bills', or if the verdict is not `candidate`. The first trial earned less than bills while in the market from 2020, so a pass here would need the years from 2009 to 2020 to carry it.
