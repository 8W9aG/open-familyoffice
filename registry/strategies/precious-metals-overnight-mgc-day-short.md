# Micro gold futures (MGC) long over the night and short over the US day

Draw `draw-1209232433`: a revise draw for `precious-metals-overnight-mgc` (`strategies`, `futures`, `hourly`). This unit is trial 6 of `family: precious-metals-overnight`. The five earlier members stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **Trials 1 and 2, `precious-metals-overnight` and `precious-metals-overnight-gld`** (`GLD`, `SLV`): rejected. Every night in the ETFs, on Alpha Vantage's hourly bars from 2004, with the range estimate of the spread, lost all capital.
- **Trial 3, `precious-metals-overnight-gc`** (`GC`, 17:00 to 08:00 ET): rejected on costs. Before costs, the night bars made +0.79 bps a bar (`t` +2.58), and the US-day bars lost −0.29 bps a bar.
- **Trial 4, `precious-metals-overnight-mgc`** (`MGC`, the same window, a quoted 1 bp spread): rejected only by the DSR (0.000) and, at first, StepM. Net Sharpe ratio +1.27 on the refreshed record, with costs at about 10% of capital. But all 2.4 years of the sample are in a gold bull market. The unit was long gold for 61% of the hours, so most of its return can be gold's rise, not a night effect. The thesis's own risk note said that the test could not separate the two.
- **Trial 5, `precious-metals-overnight-gld-selloff`** (`GLD` after a US-day drop): rejected. The filter chose no better nights before 2024.

So what failed in trial 4 is that its return does not show a night effect apart from gold's trend. This trial addresses that. It removes most of the trend from the book by going short in the US day, so that what is left is the gap between the night and the day.

## The claim

In COMEX micro gold futures, the return of the night (17:00 to 08:00 ET) is more than the return of the US day (08:00 to 17:00 ET). A book long over the night and short over the day earns more than bills after a quoted spread, IBKR's fees and UK tax, and its return does not come from gold's trend.

## The mechanism

Blose, Gondhalekar and Kort (2018) find that gold's return comes overnight, not in the US day. The proposed causes are physical demand in Asia and the London price auctions, which bid gold up outside US hours, and US-hours paper selling by hedgers and leveraged traders, which pushes it down in the day. Lou, Polk and Skouras (2019, `docs/literature/overnight-intraday-tug-of-war.md`) find the same split in stocks, from two clienteles that trade at different times, where each part of the day reverses the other. If those clienteles exist in gold, the night and the day have returns of opposite sign. Then a book long at night and short in the day earns both parts, and its exposure to gold's trend is less than a night-only book's. The losers are the US-hours sellers, who sell below the price that the night pays.

A long night and a short day are not neutral to the trend: the night is 14 hourly bars and the day is 9 (CME closes from 17:00 to 18:00 ET). So the book is long the trend for about 5 bars of 23, against 14 of 23 in trial 4. That cuts the trend's part by about two thirds.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy has been read, so this thesis gives no sample end and no publication day, only the year of the issue (as in trials 3 to 5). Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213, reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. It also warns that a book that trades twice a day is sensitive to costs.
- `precious-metals-overnight-gc` and `precious-metals-overnight-mgc` (this registry): the measured night and day returns of COMEX gold, and the window.

This run is unattended (`OFO_UNATTENDED=1`), so no new source was read.

## The exact rule

- Family: `precious-metals-overnight` (trial 6).
- Ticker: `MGC` (Yahoo's continuous front month `MGC=F`, with its registered quoted spread of 1 bp).
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`, the same as trials 3 and 4, not fitted. `half: 0.5`, a constant that centres the night flag on 0.
- Score: `difference(or(ge(clock(America/New_York), $open_hour), lt(clock(America/New_York), $exit_hour)), $half)`. It is +0.5 at a bar in the night window and −0.5 at a bar in the day window.
- Sizing: `weights: equal`, `side: sign`. So the book holds one `MGC` notional long from the 17:00 close to the 08:00 close, and one short from the 08:00 close to the 17:00 close. Each switch reverses the whole position. The capital that the futures do not post earns bills.

## The result expected, and what refutes it

Expected: on trial 3's bars, the night earns about 14 × 0.79 ≈ 11 bps a day before costs, and the short day about 9 × 0.29 ≈ 2.6 bps. Two full reversals a day cost about twice trial 4's 1.6 bps a round trip, about 3 bps a day. So net, about +10 bps a day over bills, with less of the trend in it than trial 4.

Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if the DSR over the family's 6 trials is less than 0.95. Refuted as a mechanism if the day bars' mean return, before costs, is not below 0 on this sample, so the short leg earns nothing. Refuted as a revision if its net Sharpe ratio is not more than trial 4's (+1.27 on the refreshed record).

The known risk is the same as trial 4's: 2.4 years of hourly bars give the DSR little power over 6 trials, and trials 1 and 2's very negative Sharpe ratios make the family's spread of Sharpe ratios large. A fail only on the DSR would say that the unit needs a longer sample (`databento-cme`), not that the night-minus-day gap is absent.
