# REITs for a week after a day of heavy falls, hourly

Draw `draw-1227232028`: a revise draw for an hourly strategy in the real estate market. It revises `etf-rod-intraday-momentum`, and it is trial 3 in that family. This thesis was written before any test.

## What failed in `etf-rod-intraday-momentum`

`etf-rod-intraday-momentum` held `VNQ`, `SMH` and `SPYD` from 15:30 to 16:00 each day, long or short by the sign of the day's return so far. `etf-rod-intraday-momentum-timed` moved its window by one bar. Both are `rejected`. Three things failed:

- **They traded every day, however small the signal.** Each paid a full round trip for half an hour of exposure. Costs took far more than any gain.
- **The signal had almost no size.** In the first write-up, `VNQ` followed its day by 0.73 bp in the last half-hour, before costs. No realistic cost leaves a profit from that.
- **The rule could not read the whole day.** The return to 15:30 is not known when an order that fills at 15:30 is placed.

A better entry can't mend a move of 0.73 bp. So this revision keeps the signal, the day's return to 15:30, and changes what it trades. It trades only after a large fall, and it trades the days after the close, not the last half-hour.

## The claim

When `VNQ` has lost more than 2% from the previous close to 15:30, part of the fall by the close is price pressure from traders who must sell that day. That part comes back over the next week. So holding `VNQ` for the five sessions after such a close, and bills at other times, has a higher Sharpe ratio after costs than `VNQ` held always.

## The mechanism

- **Who sells.** The hedging that the family rests on is in proportion to the day's move. Daily-reset leveraged funds, such as `DRN` and `DRV` on real estate, must sell into the close after a fall. So must dealers who are short options. They trade for their hedge, not for value, and they pay for it.
- **Who buys.** Someone must hold what they sell overnight. That buyer asks for a lower price, and earns it back as the pressure passes. This rule is that buyer.
- **Why large falls only.** Forced selling grows with the move, and the cost of a trade doesn't grow as fast. A 2% fall is an arbitrary round number, larger than an ordinary day.
- **Why long only.** A short after a large rise would pay the premium of REITs and a borrow fee. The tax rules here don't cover shorts either.
- **Why it may fail.** A large fall can also be news about rates, credit or rents, and it can continue for weeks, as in 2008. Then the rule buys too early, and often.

## The sources

- **Main source:** Baltussen, Da, Lammers and Martens (2021), "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142(1), 377–403, the family's source. Issue #1070 asks for its review. As I recall its abstract, the effect in the last half-hour reverts over the next days. This run was unattended and read no paper, so that sentence is from memory and needs the review to confirm it. The paper studies futures. It doesn't test this rule. The spec gives `published: 2021`, as the family does. I know no sample end, so I give none.
- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in single stocks as the price of liquidity.

**What was known before the test.** I knew these facts, so the idea carries hindsight:

- In the first write-up, `SMH` reversed in the last half-hour and `VNQ` did not.
- REITs fell far in 2008 and in March 2020, and recovered each time.
- `bond-etf-heavy-selling-rebound-hourly` buys bond funds for 35 bars after an extreme fall on heavy volume. It is `rejected`, with a small gain over bills. This rule has the same holding time. It differs in its asset, its fixed line, and its entry at the close only.

## What the dependency graph says

`VNQ` has no report in `docs/tickers/`. `registry/graphs/suggested-edges.json` holds no edge on it. The rule reads only `VNQ`'s own price, and uses no edge.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of its registered source, Alpha Vantage.
- **Signal:** the total return over 6 bars (`rod_bars: 6`), read at the 15:30 bar. The newest closed bar then ends at 15:30, and six bars before it is the previous 16:00 close. A dividend is added back, so an ex-date is not a fall. On a day after an early close, or with a missing bar, the window moves by the missing bars.
- **Entry:** when that return is below `fall: -0.02`, the order fills at that day's 16:00 close.
- **Hold:** 35 bars (`hold: 35`), five sessions, to the 16:00 close. A new signal in that time starts the count again.
- **Otherwise:** three-month Treasury bills.
- **Size:** the whole book.
- **Benchmark:** `VNQ` bought and held. The rule is long only, so against bills it could pass on the premium of REITs alone.
- No other value of the line, the holding time or the hour was tried.

## The result expected, and what refutes it

Expected: `VNQ` held on 10% to 25% of the hours, in clusters in 2008 to 2009, 2020 and 2022. A return in those hours above the mean return of `VNQ`, and costs below a third of the Sharpe ratio before costs.

Refuted if the Sharpe ratio after costs is at or below that of `VNQ`, or if the mean return in the held hours is no higher than that of random hours with the same exposure (the harness's exposure null). A gain that disappears without 2008 to 2009 and 2020 is weak evidence, so the write-up reports the result without them.
