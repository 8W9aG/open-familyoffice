# Bid as a maker for a day for the Kalshi Fed, CPI or payrolls side that fell 10c or more in an hour

Draw `draw-1208185118`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-jump-fade` as the second trial in its family. This thesis was written before any test.

`kalshi-hourly-jump-fade` bought the side that fell 10c or more in an hour, as a taker, within the next hour. Its positions earned +1.3% on each dollar staked, but the bankroll earned only the bill rate, and the unit was rejected. Its write-up gives three failures, and this revision addresses each one:

1. **It looked for the wrong counterparty.** A taker's fill needs a later trade in which another taker bought the same side. After a jump, takers are selling that side. So 897 of 1,074 orders found no fill. This revision rests a bid, which those sellers can fill.
2. **An order lived for one hour, and its stake was 2%.** The mean gross exposure was 0.47%, under the harness's least of 1%. This revision leaves the bid on the book for 24 hours and stakes 5%, the two values that `kalshi-quiet-dip-maker` fixed for the same two failures.
3. **One small trade could make the jump.** The replay fills a bid only at a later trade below its limit. So a fill here needs a second trader to sell below the jump's price, and a lone print that nobody follows buys nothing.

The signal doesn't change: the same series, window, move and price band. The revision doesn't use the split by series and side that the first trial found after its test, where CPI and payrolls yes earned.

## The claim

After the yes price of a Kalshi Fed, CPI or payrolls market moves by 10c or more within one hour, a maker's bid for the side that fell, at its price after the fall, left on the book for up to 24 hours and held to settlement, earns more than the bill rate on the bankroll after Kalshi's maker fee.

## The mechanism

Traders who react to a headline, or to the move itself, take what liquidity a thin book has, and they push the price past the probability that the news supports. The book is then empty on the side that fell. A bid there supplies the liquidity that the late sellers pay for. Those sellers, who chase the jump, lose to the rule. The maker's fee is one-quarter of the taker's fee that the first trial paid.

The main risk is adverse selection. A bid fills only when the price goes on falling through it, so it buys the jumps that continue, which may be the ones that are news. A jump that reverses at once never fills it. `kalshi-dip-bounce` lost 13.9% a dollar on bids at a five-day low for this reason. `kalshi-quiet-dip-maker`, with bids of 24 hours, earned +4.5% a dollar, but its mean position lost. The test is whether the overreaction after a fast jump is larger than that selection.

## The sources

- Sung, McDonald, Johnson, Tai and Cheah (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", European Journal of Operational Research 272(1), 389–405, doi 10.1016/j.ejor.2018.06.024. This is the idea's source, as for the first trial. This thesis read none of its text. It rests on the finding that `kalshi-daily-vwap-reversal` quotes: the relationship "is consistent with participants over-reacting to price movements". Published in 2019. Its sample end is not known here, so none is given. Issue #1743 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: on Kalshi, makers lose far less than takers.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: simple contrarian rules lost on Kalshi, before and after costs. This is evidence against the claim. It read daily candles, and it did not test a fade of a jump within the day.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days.
- The jump: the same as `kalshi-hourly-jump-fade`. The last trade must be in the last `fresh` = 1 hour, at the yes price p. The price before, q, is the market's last trade strictly before `fresh` before the decision, and in the last `base` = 24 hours. When p − q is `move` = 0.10 or more, the side is no. When q − p is 0.10 or more, the side is yes. Prices are rounded to the cent first.
- Price band: only a side whose price after the jump is from `low` = 0.15 to `high` = 0.85.
- Entry: a maker's bid for that side at its price after the jump, with `stake` = 5% of the bankroll. It stays on the book for `rest` = 24 hours, or until the market closes when that is sooner. It fills only at later trades in which a taker sold that side below the limit, at the limit, up to each trade's size. Kalshi's maker fee is paid on each fill.
- One position: while a bid is on the book, or once a market has a fill, the replay drops later orders for that market. When a bid ends with no fill, a new jump in the market can place a new one.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: more than the first trial's 16% of orders fill, the mean gross exposure is above 1%, and the side bought wins more often than its cost says, so the bankroll earns a little more than bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the unit over the family's two trials. A loss on each dollar staked would say that a seller who trades through the price after a jump has news, and that adverse selection is larger than the overreaction.
