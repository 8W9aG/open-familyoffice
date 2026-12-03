# Long euro futures in US trading hours

Draw `draw-1202055141`: an explore draw for an hourly strategy in the futures market. It was drawn before #1229 and #1235 fixed the hourly feed and the clock, and held until both merged. This thesis was written before any test.

## In brief

- **Claim:** The dollar falls against the euro in US hours, so holding euro futures then beats bills after costs.
- **Rule:** Hold 6E long from 12:00 to 20:00 London time, else bills.
- **Result:** Sharpe -2.31 against buy and hold's -0.58 from 2024 to 2026, with a drawdown of 19% against 10%; rejected.

## The claim

A currency weakens in its own country's trading hours (Breedon and Ranaldo 2013), so the dollar falls against the euro in US hours. Hold CME euro futures (6E) long from 12:00 to 20:00 London time, and bills otherwise. The book earns more than bills after costs.

## Why futures, after `eurusd-us-hours`

`eurusd-us-hours` tested the same thesis on Yahoo's spot EURUSD and was rejected. Its costs were 103% of capital, because the harness charged its FX fills on the stock venue at USD 0.005 a "share" of one euro (#1189), and on the bars a day late (#1229). A future is charged per contract on a futures venue, so its fees are in the right unit. The spread is still the range estimate (#1175), so costs may still be too high, but the sign before costs is a clean test.

## The mechanism

As in `eurusd-us-hours`: local investors and firms buy foreign currency in their own hours, so US buyers of euros push the dollar down in the US afternoon, and the move isn't fully reversed overnight. The losers are those who trade currency at the time their own market is open, without regard to the hour.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. #1176 holds its review.
- `eurusd-us-hours`'s run, on spot EURUSD.

## The exact rule

- Ticker: 6E, Yahoo's continuous front-month euro futures, hourly bars.
- Horizon: hourly.
- Signal: hold while `clock(Europe/London) >= $from and clock(Europe/London) < $to`, with `from: 11` and `to: 19`. A gate on hour c holds from c+1 to c+2 (#1235), so this holds 6E from 12:00 to 20:00 London, the window `eurusd-us-hours` named.
- Sizing: the whole book long 6E in those hours, else bills.
- Benchmark: the default, 6E bought and held.

## The result expected, and what refutes it

Expected: a positive mean return in the held hours before costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a day, and the spread is range-estimated, so costs may decide it. If so, the sign before costs is the part of the claim the data can speak to.

## The result

The test: `scripts/backtest.py euro-futures-us-hours`, on Yahoo's hourly 6E futures from 2024-07-12 to 2026-12-02 (13,720 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.011 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over 6E held is −0.000013 a period.

| Metric | Strategy, net | 6E bought and held |
| --- | --- | --- |
| Total | −16.7% | −0.6% |
| A year | −7.4% | −0.3% |
| Volatility | 5.0% | 7.1% |
| Sharpe ratio | −1.49 | −0.00 |
| Max drawdown | −18.7% | −10.1% |

The book held 6E 35.0% of the hours. Costs came to 18.4% of capital. The harness reports that they take 4200% of the Sharpe ratio before costs, so that ratio was positive but near zero.

**The thesis did not hold.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations, and both apply. Before costs the US hours earned about nothing for the euro, a positive mean too small to tell from zero in two and a half years. So the pattern didn't show here, and two trades a day turned nothing into a loss.

**The cost unit mattered, but didn't decide it.** On futures the costs were 18.4% of capital, against `eurusd-us-hours`' 103.4% on spot FX (its current record, from 2024-02-15), so #1189's stock-venue fee was most of the spot version's cost. The rest here is the range-estimated spread (#1175). With no edge before costs, neither fix would save the rule.

## What it did without

- **A quoted spread for futures.** 6E is on the range estimate (#1175).
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464).
- **A long sample.** About two and a half years of hourly bars.
- **The paper's own hours.** Only summaries were read (#1176).

## Literature issues opened

None new. #1176 holds the review of Breedon & Ranaldo (2013).
