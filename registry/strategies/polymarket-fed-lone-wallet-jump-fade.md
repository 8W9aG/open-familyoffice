# Fade a jump in a Polymarket Fed market that one wallet made

Draw `draw-1231085405`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). This unit takes the second, `POLYMARKET-FED`, which only one unit has used, and the dataset `polymarket-wallets`, which names the taker's wallet on each trade.

This thesis was committed before any test. Only signals were counted first, on the trades to 30 December 2026: how many hours had a move of 3c, 5c or 10c, and how many of those one wallet made. No payout and no later price was read. The count set `move` at 5c, because 10c left 328 signals in 181 markets, and 5c gives 1,062 signals in 294 markets.

## In brief

- **Claim:** When one wallet moves a Polymarket Fed price by 5c in an hour, the move goes too far.
- **Rule:** Each hour, buy the side that fell, at 15c to 85c, 1 to 90 days before the close, with 2% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.00 and +4.4% a year, against bills' +4.5% a year, from 2023 to 2026, with a drawdown of 8.9%; rejected.

## The claim

When the price of a Polymarket Fed market moves by 5c or more within an hour, and one wallet bought at least 80% of the dollars on the side that rose, the move goes too far. The side that fell then wins more often than its price says, by more than Polymarket's taker fee and the bill rate. So the bankroll's mean excess return over bills is above 0.

## The mechanism

News about the Fed is public. A data release or a speech reaches many traders at once, so many wallets should trade on it in the same hour. A move that one wallet made is more likely to be the price of its own haste: it wanted size now, and it walked up a thin book. The price should then come back as others refill the book. The loser is the wallet that paid for immediacy. The buyer of the other side is paid for supplying it.

Why it may fail:

- The lone wallet may be the first to react to news, or may know more than the market. Mitts and Ofir (2026) use bet size and concentration as signs of informed trading on Polymarket.
- Others may refill the book within minutes. The rule acts at the end of the hour and fills at later trades, so it may buy after the price is back.
- `kalshi-hourly-jump-fade` and `kalshi-jump-fade-maker` faded all jumps of 10c on Kalshi, and both were rejected. Neither could tell news from one trader's order. That is the gap that this unit tests.

## The sources

- Sung, McDonald, Johnson, Tai and Cheah (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It is the source of the family's idea, and issue #1743 asks for its review. This thesis read none of its text. It was published in 2019, and its sample end is not known here. All of this test is after 2019.
- Mitts and Ofir (2026), `docs/literature/informed-trading-prediction-markets.md`: evidence against the claim, as above.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers on Kalshi lose far more than makers, so a taker's haste costs money. This rule is also a taker and pays a fee.

## What the dependency graph says

The graph holds price and macro series, not event contracts, so no edge points at this ticker, and it has no research report. The rule uses no edge.

## The exact rule

- Series: `POLYMARKET-FED`, every Polymarket market in an event with the tag `fed-rates`.
- Decision: once an hour, on the hour (UTC), for each open market that closes from `min_days_to_close` = 1 to `days_to_close` = 90 days later. The last day is left out, because the decision itself moves it.
- The move: p is the price of the last trade, which must be in the last `fresh` = 1 hour. q is the price of the last trade strictly before that hour, and in the last `base` = 24 hours. The move p − q, with each price rounded to the cent, is at least `move` = 5c up or down.
- One wallet: add the dollars that each taker wallet spent in that hour on the side that rose. The largest wallet spent at least `share` = 80% of them, and at least `min_dollars` = 100 dollars. A small print by one wallet is not a push.
- Side: the one that fell, if its last price is from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 2% of the bankroll for each market, and each market is bought at most once.
- Fill: as a taker, at the prices of later trades on the same side within the hour, up to each trade's size less the replay's haircut. Each fill pays the fee of `polymarket-economics` on its date.
- Exit: none. Each contract is held to its payout, so the rule crosses the spread once.
- Idle cash earns the bill rate, and the benchmark is cash.

## The family

This is the idea of `kalshi-hourly-jump-fade` on a new venue with a new filter. So the spec names that family, and the deflated Sharpe ratio counts its trials.

## The result expected, and what refutes it

Expected: a gain of a few cents a contract after fees, and a small one on the bankroll, because one hour's trades on the unpopular side are few.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the rule. A loss on each dollar staked would say that a lone wallet's push is information, not haste.

## The test

`scripts/backtest.py polymarket-fed-lone-wallet-jump-fade` replayed the rule on the 1,223 markets of `POLYMARKET-FED` from 8 December 2023 to 31 December 2026, 1,120 daily periods, with `open_familyoffice/betting/event_replay.py`. The replay decided each hour. The rule is `open_familyoffice/strategies/polymarket/wallets/polymarket_fed_lone_wallet_jump_fade.py`, which finds the move with the function of `kalshi-hourly-jump-fade`. It ran once, with the parameters of the thesis. The trades came from the Modal Volume on 31 December 2026.

The family now has three trials. The two Kalshi members ran again at their own dates to count the third. Both are still rejected, with the same returns.

## The result

**Rejected, and the claim is refuted.** The rule made +4.4% a year net of costs and before UK tax, against bills' +4.5%. The Sharpe ratio was +0.00, the volatility 3.8% a year and the largest drawdown 8.9%. The mean excess over bills was 0.000% a day. Three checks failed:

- The deflated Sharpe ratio was 0.333 over the family's 3 trials, under the level of 0.95.
- StepM did not reject a zero alpha at a family-wise error of 10%.
- After UK tax, the monthly Sharpe ratio's gap over bills had a p-value of 0.535 over 37 months, above the level of 0.10.

The rule gave 1,062 orders in 294 markets, and 176 markets filled. 143 of these have settled and 33 are open. The mean gross exposure was 1.6%. The rest of this section comes from a script outside the repo. It ran after the test, and its daily returns match the record.

**The price came back a little, but not for this rule.** These are the mean prices of the side bought, over the 143 settled positions:

| Time | Price |
| --- | --- |
| Before the lone wallet's hour | 55.7c |
| At the decision, after the push | 45.0c |
| Paid, with the fee | 48.3c |
| Last trade within 24 hours of the decision | 46.5c |
| Payout | 49.7c |

So the price fell by 10.7c and recovered 1.5c in a day. The fills cost 3.3c more than the price at the decision, which is more than that recovery. The payout was 4.7c above the price at the decision, but only 1.4c above the cost. With 143 positions, that gap can't be told from zero.

**The money was in the wrong positions.** Each dollar staked lost 1.5%, although the mean position won a little more often than it cost. The positions closed on 51 dates, and the outcomes of one meeting settle together. A bootstrap over those dates gives a 90% interval of -35% to +28% for the return on each dollar, so the sample is far too small to show a gain or a loss.

| Group | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| Bought in 2024 | 19 | 56.0c | 57.9% | -25.2% |
| Bought in 2025 | 45 | 50.0c | 60.0% | +33.0% |
| Bought in 2026 | 78 | 45.4c | 41.0% | -4.1% |
| Lone wallet spent 100 to 250 dollars | 51 | 47.0c | 47.1% | +38.1% |
| Lone wallet spent 250 to 1,000 dollars | 50 | 49.6c | 54.0% | +2.7% |
| Lone wallet spent 1,000 dollars or more | 42 | 48.4c | 47.6% | -9.9% |

One position was bought in 2023, for 19 dollars. The worst closing date, 16 September 2026, lost 4,787 dollars on four positions, which is more than the net loss of 525 dollars on all of them. These groups were not in the thesis, so they are not evidence for a new rule.

## Did the thesis hold?

**No.** A lone wallet's push was mostly not haste that others soon put right: the price kept most of the move a day later. The wallet filter also gave no better result than fading every jump on Kalshi, where `kalshi-hourly-jump-fade` made about the bill rate too. This test didn't run the jumps that many wallets made, so it can't say whether those revert less.

**After the source.** Sung et al. was published in 2019, so the whole test is after it, and the edge did not hold.

## What the unit had to do without

- **An order book.** The rule reads the last trade, which may be at the bid or at the ask. Part of the 3.3c between the decision and the fill is that spread. Quotes would show how much of each push was only a trade that crossed it.
- **Larger fills.** The median settled position cost 36 dollars, where a full stake is about 2,000. Only 9 of the 176 positions cost more than 1,900 dollars.
- **Owners of wallets.** One trader can use many addresses, so a push by one person can look like many wallets. The rule then skips it.
- **The tag's history.** The markets are those that have the tag `fed-rates` today. The data don't say when a market got it.
- **Two payouts.** Two closed markets have no payout in the store.

## Literature

Sung et al. (2019) is already issue #1743, and the other two sources are reviewed in `docs/literature/`. No new source was cited, so no literature issue was opened.
