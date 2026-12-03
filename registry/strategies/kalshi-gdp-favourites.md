# Buy the favourite side of Kalshi's quarterly GDP markets in their last three weeks

Draw `draw-1203183316`: an explore draw for a quarterly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first. The contract replay doesn't read Polymarket yet (#1752). Kalshi's CPI, payrolls and Fed series already have many units. So this draw registers Kalshi's GDP series, `KXGDP`, as the ticker `KALSHI-GDP`. Its markets settle once a quarter, on the BEA's advance estimate. The strategy decides once a day, but it buys each market at most once, in the market's last 21 days, and holds it to its payout.

## The claim

In the last three weeks before the BEA's advance estimate of a quarter's GDP growth, the outcome that Kalshi's GDP markets favour wins more often than its price says. So buy the favourite side of each Kalshi GDP market in its last 21 days, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

The advance estimate of GDP is not a surprise in the way that a CPI or payrolls print is. It sums monthly data that are mostly public before it: retail sales, industrial production, trade, inventories, construction spending and the price indexes. Public nowcasts, such as the Atlanta Fed's GDPNow and the New York Fed's Staff Nowcast, turn those data into a forecast of the advance estimate, and they update after each release. In the last three weeks before the advance estimate, most of the quarter's third month is in. So the outcome is close to known for a threshold that is far from the nowcast.

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear contracts slightly more often. A GDP market in its last three weeks puts the two together. The buyers of the cheap side pay for a large miss of the nowcast, and the rule sells to them by buying the dear side. The losers are the buyers of the long shot.

The rule is in the same family of ideas as `kalshi-macro-favourites` (CPI and payrolls, rejected, Sharpe −0.63) and `kalshi-fed-final-week-favourites` (Fed, rejected, Sharpe +0.28, with too little exposure). It differs from each in its series and in one way of its rule:

- A CPI or payrolls print comes from a survey that is mostly unknown until its release. The advance estimate of GDP is built mostly from data that are public before it.
- The Fed unit held almost nothing: 43 of 420 orders filled, and its mean gross exposure was 0.17%. A GDP quarter has fewer markets than a year of Fed meetings. So this rule buys over a longer window, 21 days, and stakes more on each market, 5%, so that its exposure can pass the harness's least of 1%. These values are chosen here, before the test, and they are not searched.

So this unit is a new trial, not a revision of either, and its spec names no `family`.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.
- The Atlanta Fed's GDPNow and the New York Fed's Staff Nowcast: public nowcasts of the advance estimate. They are the mechanism's evidence that the outcome is mostly known before the release. Their page could not be read here, so this thesis states no number for their accuracy.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.

## The exact rule

- Series: Kalshi's `KXGDP` (the BEA's advance estimate of a quarter's real GDP growth, seasonally adjusted and annualised), with its earlier `GDP-` markets. Each market is one threshold for one quarter, such as "growth is above 2.0%".
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 21 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, buy yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.15, buy no. Else buy nothing. This is the band of `kalshi-macro-favourites`.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, with this spec's parameters.

## The result expected, and what refutes it

Expected: a return on the money staked of a few percent after fees in each quarter, which gives the bankroll a small excess over bills, with rare losses of the full stake when the advance estimate misses the nowcast by much.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.
