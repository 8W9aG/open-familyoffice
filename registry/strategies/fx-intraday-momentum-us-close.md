## The claim

A currency pair's move over the FX day's first part, from the 17:00 New York close to 10:00 New York time, predicts its move in the last hour of the US equity session, 15:00 to 16:00 New York time, in the same direction. A rule that holds each of five dollar pairs long or short in that hour by the sign of its earlier move, and bills at other times, earns more than bills.

## The mechanism

Gao, Han, Li and Zhou (2018) find this pattern in SPY: the return from the previous close to 10:00 predicts the last half-hour. They give two causes. Traders who rebalance late, such as funds that trade near the close, carry the morning's information into the end of the day. Dealers who are short gamma hedge in the direction of the day's move, and they do most of it near the close. The pattern is stronger on volatile days, on days with macro news and on days of high volume (`docs/literature/market-intraday-momentum.md`).

In FX, the hour before the US equity close has both of these. Equity investors with foreign holdings hedge their currency exposure in the dollar, and US-listed funds and FX option dealers close their books in New York. The first part of the FX day holds the Asian and European sessions and the first US hour, which is the FX equivalent of the paper's overnight and first half-hour: the paper finds that its signal comes "largely" from the overnight part. Those who lose to the rule are the late traders who must trade in that hour whatever its price, and who pay a dealer to absorb it.

It is an `explore` draw on hourly `fx`. No hourly strategy in the repo tests intraday momentum on a currency. The earlier hourly FX units test the local-hours pattern (`eurusd-us-hours`, `aud-nzd-sydney-hours-short`), the fixes (`usd-european-fix-reversal`, `usdjpy-gotobi-tokyo-fix`) and FOMC days (`fomc-eurusd-dollar-short`). Each was rejected.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Its sample is SPY from 1 February 1993 to 31 December 2013, so its sample end is 2013-12-31 (as `docs/literature/market-intraday-momentum.md` gives it). It was published in 2018. Its own test is on US ETFs, not currencies, so this unit is an extension of the paper to a new market, not a replication.
- No page in `docs/literature/` reviews an FX test of intraday momentum. This run is unattended (#1528), so no web source was read.

## The exact rule

- Tickers: `USDCAD`, `USDCHF`, `GBPUSD`, `NZDUSD` and `USDJPY`, Yahoo Finance's hourly bars, the draw's five suggestions. Each pair is traded on its own sign, so the base currency doesn't matter.
- Horizon: hourly.
- Signal: `lag(return(price, day_bars), wait)`, with `day_bars: 17` and `wait: 4`. At the decision at 14:00 New York time, the rule reads the bars closed by 14:00. Its `price` is the 14:00 close, so the price 4 bars before is the 10:00 close, and the return over 17 bars before that runs from the 17:00 close of the previous day to 10:00. On a Monday, the window starts at Sunday's 17:00 open. A missing bar shifts the window by one hour.
- Gate: `clock(America/New_York) >= $start and clock(America/New_York) < $end`, with `start: 14` and `end: 15`. A rule acts at a bar's start and fills at that bar's close (`registry/README.md`, *When a rule acts*). So the rule enters at 15:00 and holds to 16:00 New York time.
- Sizing: equal shares, a fifth of the book in each pair, `side: sign`: long when the signal is above 0, short when it is below 0.
- Benchmark: cash (three-month bills), because the rule is long and short in turn.
- Costs: the tickers' quoted spreads, 1 to 3 bp each, and the pairs' carry (`fxcarry`).

The paper's choices were kept, not tuned: its signal ends one window after the open, and its trade is the last part of the US session. The hour from 16:00 to 17:00 New York time is the FX day's real end. It was not used, because FX volume is near its daily low in that hour, and the paper finds the pattern in high volume. This choice was made before the test.

## The result expected, and what refutes it

Expected: a small positive return before costs. Hourly FX moves in that hour are of the order of 5 bp, and an edge of the paper's size, a hit rate of about 54%, gives under 1 bp a day. The rule makes two fills a day at half of a 1 to 3 bp spread each, so costs take about 2 bp a day. So the net return is likely below bills, and two years of data can't tell a small edge from noise.

Refuted: a return before costs that is not positive, which says the morning's move didn't carry into the hour before the US close over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.
