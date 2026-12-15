# Crypto 90-day momentum on BTC and ETH with a hysteresis band, half the book a coin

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

Refuted if the Sharpe ratio after costs is not above +1.01, or if turnover doesn't fall below 1.61%. The weekly trades back to 50% each, as prices drift, are not changed by this rule, so turnover can't fall to zero. The DSR counts twelve trials in the family now, so a pass of the DSR is a high bar. Beating 1/N on return is not expected.
