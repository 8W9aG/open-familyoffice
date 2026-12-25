# Long Treasuries for two days after a 10- or 30-year auction that dealers had to absorb

Draw: `draw-1218173628` (explore, bonds, hourly). A second trial in the `tlt-dealer-heavy-auction-hourly` family.

## In brief

- **Claim:** Treasuries recover most after the auctions that dealers had to absorb, so TLT beats bills in the two days after them.
- **Rule:** Hold TLT for 48 hours after a 10- or 30-year auction whose dealers' share is above its mean over eight auctions, else bills.
- **Result:** +1.7% a year against bills' +1.5% from 2009 to 2026, Sharpe +0.06, with a drawdown of 10%; rejected.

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

## The test and the result

Backtested in `backtests/tlt-dealer-heavy-auction-10y-30y.json` from 2009-09-10 to 2026-12-17, 30,360 hourly bars, with `scripts/backtest.py --family`, so both records count 2 trials.

**Verdict: `rejected`.** The thesis is refuted.

| | This rule, net | Bills (the benchmark) |
| --- | --- | --- |
| Return a year | +1.7% | +1.5% |
| Sharpe ratio | +0.07 | |
| Largest loss | 10.2% | |

- **In the market** for 5.9% of the bars (1,804). The mean return in those bars was +0.003% a bar. The exposure null's p-value is 0.41, so random windows of the same length did about as well.
- **Checks failed:** deflated Sharpe ratio (0.20 against 0.95, over 2 trials), StepM, and the excess after costs and tax (−0.000020 a period). The costs took 7% of the Sharpe ratio before costs, within Carver's limit. The mean excess over `AGG` is below 0 too.
- **After the source** (sample end 2008-06-30): the whole run is after it, and the mean excess over bills is +0.0000016 a period, about zero.
- **The diagnostic.** After an auction with a high dealers' share, `TLT`'s return over the next 48 hours averaged +9.0 bp (standard error 9.8 bp, 171 auctions from late 2008). After a low share it averaged +9.3 bp (7.8 bp, 257 auctions). Both halves earned about +21 to +26 bp from late 2008 to 2016, and about −2 bp from 2017 to 2026. So the window after an auction earned something before 2017, whatever the dealers took, and nothing since. The dealers' share selects no better windows. This agrees with `tlt-post-auction`, whose edge was mostly before 2008.

## What it did without

The same as the first trial's: the auction's tail against the when-issued yield is not in the data (#1395), so the dealers' share stands in for a weak auction. A dataset of when-issued yields is recorded under `wanted`.

## Literature issues

None opened. #1376 covers Lou, Yan and Zhang (2013).
