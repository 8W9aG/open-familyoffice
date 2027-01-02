# Buy the favourite of Polymarket's daily Bitcoin market in its last three hours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1210125548`: an explore draw for an hourly strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset. That dataset has prices but no trades, so the contract replay can't fill an order on it. So this unit takes `POLYMARKET-BTC-DAILY`, whose markets have trades and last a day, which fits an hourly decision. This thesis was written before any test. I read no prices or outcomes of the markets in the last three hours before I wrote it.

The rule is the rule of `polymarket-btc-daily-favourites` at another time of the market's life: in its last three hours, not 12 to 17 hours before its close. So it is a new trial in that unit's family, and its spec sets `family: polymarket-btc-daily-favourites`.

## In brief

- **Claim:** In the last three hours of Polymarket's daily Bitcoin up-or-down market, the side at 70c to 95c wins more often than its price says.
- **Rule:** Each hour from 3 hours to 1 hour before the market's noon, buy a side that last traded at 70c to 95c, with 5% of the bankroll, as a taker, and hold it.
- **Result:** Sharpe -0.52 and -16.2% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 51.7%; rejected.

## The claim

In the last three hours before a Polymarket daily Bitcoin up-or-down market resolves, the side that costs 70c to 95c wins more often than its price says, by more than Polymarket's taker fee. So buy that side as a taker, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. With three hours left, Bitcoin's move since the first noon decides most markets. The favourite is the side that the move favours.

- **Who loses.** The buyer of the cheap side pays 5c to 30c for $1 if Bitcoin turns in the last hours. Bettors overpay for long shots (Snowberg and Wolfers, 2010), and on Kalshi the cheapest contracts lose most (Bürgi, Deng and Whelan, 2025). A contract that resolves in hours is the most lottery-like of all.
- **Why it might fail.** Page and Clemen (2013) explain the favourite–longshot bias on Intrade by the cost of locking up money until resolution, and find that it shrinks near expiry, where prices are close to calibrated. With three hours left, the cost of capital is near zero, so their model predicts no bias here. This test separates the two explanations: a bias that is still there in the last hours is not a cost of capital. Also, `polymarket-btc-daily-fair-value` found that the market's last price scored better than a model's chance, so the price may already be fair. And takers lose to makers, and this rule takes.

## The sources

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: on Kalshi, the return falls with the price. The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias comes from misjudged chances, not from love of risk.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias grows with the time to expiry, and is small near it. This is the explanation that the test can refute.
- `polymarket-btc-daily-favourites`, the family's first member: at 00:00 UTC, the favourites won 2.9 points more often than their price, with +4.4% a dollar staked after fees, at a t-statistic of 1.21. Rejected on a DSR of 0.877.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily`. The first outcome is Up.
- Decision: each hour, from `hours` = 3 hours before the market's noon in New York to 1 hour before it. That is three decisions a market. The replay buys a market at most once, so the rule buys at the first of these hours at which a side is in the band.
- Price: the last traded Up price, which must be at most `fresh` = 1 hour old. An older price is not read as the price now.
- Favourite: from `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is the family's, and is not tuned.
- Stake: `stake` = 5% of the bankroll per market, as in the family's first member.
- Fill: as a taker, within the hour, only at later trades in which a taker bought the same side, with Polymarket's taker fee for crypto markets from the date it began.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

- **Expected:** the favourites win more often than their mean fill price, by at least the fee, so the return on the money staked is above 0, and the Sharpe is above bills'.
- **Refuted:** the favourites win no more often than their fill price says, or the return a dollar staked is 0 or less after fees. Then the bias is gone near expiry, as Page and Clemen predict. A verdict that is not `candidate` doesn't by itself refute the claim, as in the family's first member, but it means the claim is not shown.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-final-hours-favourites` replayed the rule on the 630 days from 2025-03-16 to 2026-12-05. The family has 3 trials with this one. The rule gave 655 orders, because a market whose order didn't fill is offered again at the next hour. 382 markets filled, from 2025-06-06 to 2026-12-02. The 82 markets that closed up to 2025-06-05 record their close at 12:00 UTC, some hours before the noon in New York. The replay shows a market to the rule only before its recorded close, so it never showed these markets at 13:00 UTC or later, and the rule bought none of them. The fees were 1.23% of the starting capital, and 0.07% of the money staked. Then `--family` reran the family's other two members, so that each record counts 3 trials. Both stay rejected.

## The result

The verdict is **rejected**. The bankroll lost 17.5% a year, against bills' 4.0% a year, with a Sharpe of -0.55, a Sortino of -0.62 and a drawdown of 51.7%. The DSR is 0.041 over 3 trials. StepM doesn't reject a zero alpha, and the mean excess over cash is below 0. The position check fails for the reason that the family's first member gives: each position opens and settles between two marks at 00:00 UTC, so the check doesn't see it.

From the replay's own fills, with a scratch script that records each one:

| | Bets | Mean fill | Won | Return a dollar |
|---|---|---|---|---|
| All | 382 | 83.7c | 83.2% | -2.1% |
| Fill under 80c | 114 | 68.9c | 64.9% | -10.0% |
| Fill 80c to 90c | 124 | 85.4c | 87.1% | +2.0% |
| Fill 90c and over | 144 | 94.1c | 94.4% | +0.4% |
| Up | 195 | 84.1c | 84.1% | -0.6% |
| Down | 187 | 83.4c | 82.4% | -3.8% |
| Bought 3 hours before noon | 270 | 84.9c | 84.8% | -0.9% |
| Bought 2 hours before | 75 | 80.0c | 74.7% | -10.2% |
| Bought 1 hour before | 37 | 82.7c | 89.2% | +5.0% |

The mean last price at the decisions was 84.4c, and the favourites won 83.2% of the time, 1.2 points less often than that price. The fills were 0.65c under the decision price on the mean, because a taker's order fills at later trades on its side, and those come more on the hours that the side falls. The return a dollar staked has a standard deviation of 46%, so its t-statistic is -0.91. A bootstrap's 95% interval of its mean is -6.8% to +2.3%. The return of the bankroll is worse than the return a dollar suggests because the losses came in runs: the drawdown of 51.7% is from 5% stakes that lost in sequence.

**The thesis is refuted.** In the last three hours, the favourites won no more often than their price, and the return a dollar staked was below 0 after the fee. This is what Page and Clemen (2013) predict: near expiry, the price is close to a calibrated chance. With the family's first member, which found a bias of 2.9 points at 12 to 17 hours before the close, the pattern agrees with a bias that shrinks as the close comes near. But neither member's bias is distinct from chance, so the two don't show that pattern. They are only not against it.

**Fees.** Polymarket began to charge takers on new crypto markets in 2026. Before 2026-01-05, 142 positions lost 5.1% a dollar. From that date, 240 positions lost 0.4% a dollar. The fee was too small to decide the result in either part.

**After the source.** The spec gives no source dates, because Bürgi, Deng and Whelan state none to the day. Their sample ends in April 2025, and every fill here is from June 2025 or later, so the whole test is after their sample.

## What it did without

- **No order book.** The rule reads the last trade, up to an hour old, and fills at later trades in which a taker bought the same side. A quote at each hour would show the price that could be traded at the decision.
- **A short sample.** 382 bets over 18 months, with the first 82 markets lost to their recorded close. At a standard deviation of 46% a dollar, a t-statistic of 2 needs a mean of about 4.7% a dollar at this size.
- **A position check that can't see intraday positions**, as for the family's first member.

## Wanted

The spec's `wanted` names a historical order book, for the quote at each decision.

## Literature issues

None. The sources are reviewed in `docs/literature/kalshi-makers-takers.md`, `docs/literature/favourite-longshot-bias.md` and `docs/literature/prediction-market-calibration.md`.

## Note, 2026-12-11 (draw-1211034751)

`polymarket-btc-weekend-fresh-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.040 against the level 0.95, over 4 trial(s). The verdict stays rejected.

## Note, 2026-12-17 (draw-1216210735)

`polymarket-btc-weekend-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.011 against the level 0.95, over 7 trial(s). The verdict stays rejected.
