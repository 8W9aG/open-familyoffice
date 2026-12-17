## What failed in the family

- **Trials 1 and 2, `precious-metals-overnight` and `precious-metals-overnight-gld`** (`GLD`, `SLV`): rejected. On Alpha Vantage's hourly bars from 2004, with the range estimate of the spread, each night in the ETFs lost all capital.
- **Trial 3, `precious-metals-overnight-gc`** (`GC`, 17:00 to 08:00 ET): rejected on costs, from the range estimate of `GC`'s spread.
- **Trial 4, `precious-metals-overnight-mgc`** (`MGC`, the same window, a quoted 1 bp spread): rejected by the DSR and StepM. It beat bills, but it was long gold for 61% of the hours in a gold bull market. So its return did not show a night effect apart from gold's rise.
- **Trial 5, `precious-metals-overnight-gld-selloff`** (`GLD` after a US-day drop): rejected.
- **Trial 6, `precious-metals-overnight-mgc-day-short`** (`MGC` long at night, short in the US day, at equal size): rejected. The day bars' mean was +0.13 bps a bar (`t` +0.30), not below 0, so the short leg earned nothing. The book held equal size in each part of the day, but the night has 14 hourly bars and the day 9. So it was still long gold for a net 5 bars of 23, and its night leg had only one size.

So two things failed. Trial 4 could not separate the night effect from gold's trend. Trial 6 tried to separate them, but its sizes left it long the trend, and it read the claim as "the day falls". The claim that the night is better than the day does not need the day to fall. It needs the night's return a bar to be more than the day's. This trial tests that claim alone, with a book whose mean exposure to gold, a bar, is zero.

## The claim

In COMEX micro gold futures, the mean return of a night bar (17:00 to 08:00 ET) is more than the mean return of a US-day bar (08:00 to 17:00 ET). A book long at night and short in the day, sized so that it is long and short for the same number of bar-units each day, earns more than bills after a quoted spread and IBKR's fees. Because its mean exposure to gold is zero, its return does not come from gold's trend.

## The mechanism

Blose, Gondhalekar and Kort (2018) find that gold's return comes overnight, not in the US day. The proposed causes are physical demand in Asia and the London price auctions outside US hours, and a premium for holding risk while US markets are shut. Lou, Polk and Skouras (2019, `docs/literature/overnight-intraday-tug-of-war.md`) find in stocks that the night and the day are priced by two different clienteles. If gold has such clienteles, the night earns more a bar than the day. Then a book that is long the night and short the day in equal bar-units earns the gap, and gold's general drift cancels. The losers are the US-hours traders who buy gold at a price that the night has already raised.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy has been read, so this thesis gives no sample end and no publication day, only the year of the issue (as in trials 3 to 6). Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213, reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. It also warns that a book that trades twice a day is sensitive to costs.
- `precious-metals-overnight-mgc` and `precious-metals-overnight-mgc-day-short` (this registry): the window and the measured night and day bars.

This run is unattended (`OFO_UNATTENDED=1`), so no new source was read.

**Hindsight.** Trial 6's write-up already gives the mean night and day bars on these same `MGC=F` bars (+0.69 bps against +0.13 bps a bar, 2024 to 2026). So this trial is not out of sample. It is one more trial on the same data, and the family's DSR counts it (7 trials). Only a longer sample (`databento-cme`) can test the gap out of sample.

## What the dependency graph says

No ticker report covers `MGC` or `GC` (`docs/tickers/`). The graph's edges onto `MGC=F` and `GC=F` are daily or monthly (for example `DGS3` and `DGS5` onto `MGC=F` at lag 3, sign −1, and `GLD` onto `GC=F` at lag 5), so they say nothing about the split of a day into night and US hours. The thesis uses none of them.

## The exact rule

- Family: `precious-metals-overnight` (trial 7).
- Ticker: `MGC` (Yahoo's continuous front month `MGC=F`, with its registered quoted spread of 1 bp).
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`, as in trials 3, 4 and 6, not fitted. `half: 0.5` centres the night flag on 0. `one: 1`. `night_cut: 2.8`, which sets the night's size to 1 − 1/2.8 = 9/14 of the day's. It is the ratio of the day's 9 hourly bars to the night's 14 (CME closes from 17:00 to 18:00 ET), not a fitted value.
- Score: `difference(or(ge(clock(America/New_York), $open_hour), lt(clock(America/New_York), $exit_hour)), $half)`: +0.5 at a night bar and −0.5 at a day bar, as in trial 6.
- Sizing: `weights: equal`, `side: sign`.
- Scale: `difference($one, ratio(or(ge(clock(America/New_York), $open_hour), lt(clock(America/New_York), $exit_hour)), $night_cut))`: 9/14 at a night bar and 1 at a day bar.
- So the book holds 9/14 of its capital long in `MGC` from the 17:00 close to the 08:00 close, and all of it short from the 08:00 close to the 17:00 close. Over a weekday, 14 × 9/14 = 9 bar-units long and 9 short. The capital that the futures do not post earns bills.

One exposure is left: the weekend's gap, from Friday's 17:00 close to Sunday's first bar, falls in one night bar. So the book holds gold long over each weekend at 9/14 size.

## The result expected, and what refutes it

Expected, from trial 6's bars before costs: a day earns about 14 × 9/14 × 0.69 − 9 × 0.13 ≈ 5.0 bps. Each switch trades 1 + 9/14 ≈ 1.64 of capital, twice a day. At trial 4's 1.6 bps a round trip, that is about 2.6 bps a day. So the net is about +2 bps a day over bills, near +5% a year, with a Sharpe ratio near +0.3. Costs are expected to take about half of the Sharpe ratio before costs. So the result that we expect is a rejection on trading speed, and on the DSR.

Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if the DSR over the family's 7 trials is less than 0.95. Refuted as a mechanism if the book's return before costs is zero or less, so the night bars do not earn more than the day bars at equal size. Refuted as a revision if its net Sharpe ratio is not more than trial 6's (+0.84).
