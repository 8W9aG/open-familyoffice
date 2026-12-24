# Crypto 90-day momentum on BTC and ETH with a hysteresis band, half the book a coin

## In brief

- **Claim:** A ±10% hysteresis band on the raw 90-day return cuts the flips of `crypto-momentum-90d-capped` without the lag of smoothing, so its Sharpe ratio after costs rises.
- **Rule:** Each week, hold BTC-USD and ETH-USD at 50% each from when the 90-day return is above +10% until it is at or below −10%, else bills.
- **Result:** Sharpe +1.01 against 1/N's +0.98 from 2015 to 2026, with a drawdown of 74% against 89%; rejected.

## What failed in `crypto-momentum-90d-smoothed`

It held each of BTC-USD and ETH-USD at 50% of the book while the 28-day mean of the coin's 90-day return was above zero, and bills otherwise. It is rejected: Sharpe +0.98 against 1/N's +0.98 from 2015 to 2026, with a drawdown of 73%. The DSR was 0.940 against 0.95, StepM failed, and the excess after costs and tax was below zero.

The smoothing did one part of its job. Turnover fell from `crypto-momentum-90d-capped`'s 1.61% to 1.07% a period. But the smoothed signal turned about two weeks late at each real turn, and that lag cost about as much return as the fewer flips saved. From 2022 to 2026 its Sharpe ratio was −0.14. Its write-up names what it did without: "a buffer with state", a band that enters above one level and leaves below a lower one, which cuts flips without the lag of a smoothed signal. The grammar now has that operator, `band`.

## The claim

Keep the raw 90-day return of `crypto-momentum-90d-capped`, with no smoothing, and put a band around its zero line. A coin opens its half of the book when its 90-day return is above +10%. It closes when the 90-day return is at or below −10%. Between the two lines, the coin keeps its last state. The band cuts the flips of a coin near zero, as the smoothing did, but a large move passes a line at once, with no lag. So turnover falls below 1.61% a period, and the Sharpe ratio after costs rises above `crypto-momentum-90d-capped`'s +1.01.

## The mechanism

The signal is still crypto's time-series momentum: returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). Who loses to it is as before: holders through long crypto bear markets.

The change is in when the rule trades. The raw 90-day return is noisy near zero. Each week it adds seven daily returns and drops seven from 90 days ago. With a daily volatility near 3.7%, the 90-day return moves by about 14% a week from that noise alone (√14 × 3.7%). So a coin near zero can flip each week, and each flip trades half the book. A band of ±10% is about three quarters of that weekly noise. A coin must move the 90-day return by 20 points to go from out to in and back, so a flip needs a real move, not one week's noise. A hysteresis band is the standard answer to a noisy signal near a threshold (Carver 2015, on buffering). The cost is that a trend must reach +10% before the coin opens, and fall to −10% before it closes. So the rule enters and leaves later than the raw rule at a small turn, but not at a large one: a fall of 20% in a week passes the lower line that week.

## The sources

- Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency*, *The Review of Financial Studies* 34(6), 2689–2727, as the family cites it. #1158 holds its review. Its sample end is not stated in the parts read, so the spec gives only the year it was published, as the family's other specs do.
- Carver (2015), *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`, for buffering a position so that it trades less, and for the ceiling on costs.
- Moskowitz, Ooi and Pedersen (2012), *Time series momentum*, reviewed in `docs/literature/time-series-momentum.md`, for sizing each asset on its own signal.
- `crypto-momentum-90d-capped`'s and `crypto-momentum-90d-smoothed`'s runs and write-ups.

## What the dependency graph says

BTC-USD and ETH-USD (Yahoo's series) are members of the dependency graph (build of 2026-12-08). But neither has a ticker report in `docs/tickers/`, so there is no section 4 to read for the series that predict them. The thesis uses no graph edges.

## The exact rule

`crypto-momentum-90d-capped`'s rule, with the condition put through a band.

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange.
- Horizon: weekly, at the start of each ISO week.
- Parameters: `lookback: 90`, `open: 1.10`, `close: 0.90`, `hold: 365`, `zero: 0`, `cap: 0.5`.
- Signal: `ratio(price, lag(price, lookback))`, which is 1 + the 90-day return, the same return as `return(price, 90)`. The band's lines must keep 0 ≤ `close` < `open`, so the ratio puts the old zero line at 1.
- Condition: `band(ratio(price, lag(price, lookback)), open, close, hold) > zero`. The long side opens when the ratio is above 1.10 and closes when it is at or below 0.90. The state is found from the last 365 bars, so a side also closes when the ratio was last above 1.10 a year ago. The ratio is never below −1.10, so the short side never opens.
- Sizing: `weights: equal`, `side: long`, `cap: 0.5`. Both coins open: 50% each. One coin: 50% in it and 50% in bills. None: 100% bills.
- Benchmark: 1/N of BTC-USD and ETH-USD, bought and held.
- `family: crypto-momentum`.

The band's width, ±10%, is set from the weekly noise above, before the test. It is not tuned, and no other width is tried.

## The result expected, and what refutes it

Expected: turnover under `crypto-momentum-90d-capped`'s 1.61% a period, a Sharpe ratio after costs above its +1.01, and a drawdown near its 67%, since the cap is the same.

Refuted if the Sharpe ratio after costs is not above +1.01, or if turnover doesn't fall below 1.61%. The weekly trades back to 50% each, as prices drift, are not changed by this rule, so turnover can't fall to zero. The DSR counts thirteen trials in the family now, so a pass of the DSR is a high bar. Beating 1/N on return is not expected.

## The result

The test: `scripts/backtest.py crypto-momentum-90d-band --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD bars from 2015-11-03 to 2026-12-14 (4,060 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. The rule was run once, with the values that the thesis gives.

**Verdict label: rejected.** The look-ahead oracle, position, tax and regulated venues passed. The deflated Sharpe ratio failed: DSR 0.858 against 0.95, over the family's 13 trials. StepM failed: it doesn't reject zero alpha at a family-wise error of 10%. Excess after costs and tax failed: −0.000620 a period against the benchmark.

| Metric | This rule (band) | `crypto-momentum-90d-capped` | `crypto-momentum-90d-smoothed` |
| --- | --- | --- | --- |
| A year | +48.8% | +52.5% | +51.7% |
| Volatility | 55.4% | 54.1% | 56.4% |
| Sharpe ratio | +1.01 | +1.05 | +1.04 |
| Max drawdown | −73.6% | −66.9% | −73.4% |
| Turnover a period | 1.20% | 1.60% | 1.06% |
| Total of costs | 55.3 | 76.0 | 59.5 |
| Mean gross exposure | 57.1% | 55.3% | 56.4% |
| DSR | 0.858 | 0.910 | 0.883 |
| 1/N's Sharpe ratio over the same span | +0.98 | +1.02 | +1.00 |

Each unit's numbers are from the family's rerun in this PR, on the same data to 2026-12-14. Each unit starts when its signal has enough bars, so the spans differ by a few weeks.

**Did the thesis hold? No.** The band did the first part: turnover fell from the capped rule's 1.60% to 1.20% a period, and the total of costs fell from 76.0 to 55.3. But the Sharpe ratio after costs fell from +1.05 to +1.01, below the bar that the thesis set, and the drawdown deepened from 67% to 74%. The band also did worse than the smoothing it replaced (+1.04), although it trades a little more.

Costs were not the problem. The harness's costs now take only 11% of this rule's Sharpe ratio before costs, and 13% of the capped rule's, within Carver's limit of a third. `crypto-momentum-90d-smoothed`'s write-up, under an older cost estimate, said 90%. So the trades that the band saves were cheap, and the band's lag at the lines cost more than they did: a coin enters only after a 10% gain over 90 days, and leaves only after a 10% loss, so the rule holds through the first part of each fall. Under this cost model, a rule in this family gains little from trading less.

**After the source.** The edge did not hold after Liu and Tsyvinski's publication. From 2022 to 2026 (1,809 periods), the Sharpe ratio was −0.17 against the benchmark's +0.12. Before it, +1.65 against +1.65.

## Its family's trials (2026-12-15, #1256)

This trial makes the family of `crypto-momentum` thirteen trials, and the twelve earlier members were rerun on data to 2026-12-14. One verdict changes: `crypto-momentum-180d-correction` goes from rejected to candidate, with a DSR of 0.951 against 0.947, and its write-up has a dated note. `crypto-momentum-180d-correction-capped` stays a candidate (DSR 0.951 to 0.955). The other ten stay rejected. Each member's DSR rose a little in this rerun.

## What it did without

- **A cross-section of coins with dead coins in it (#663).** The rule holds two survivor coins, so holding them is a hard benchmark to beat on return.
- **A band of another width.** The width of ±10% was set before the test, from the weekly noise of the 90-day return, and no other width was tried. A narrower band lags less, but at these costs it can't do much better than the capped rule, which has no band.
- **Drift trades.** Each week the rule trades each coin back to 50%. A rule that trades only when a weight drifts past a band would cut those trades too, but at these costs the saving would be small.

## Literature issues opened

None. Each source is reviewed in `docs/literature/` or has an issue: Liu and Tsyvinski (2021) in #1158, Carver (2015) and Moskowitz, Ooi and Pedersen (2012) in `docs/literature/`.
