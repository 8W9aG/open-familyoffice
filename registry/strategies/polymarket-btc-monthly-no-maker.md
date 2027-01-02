## In brief

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

- **Claim:** Takers buy yes too often in Polymarket's monthly Bitcoin markets, so a maker who bids for no on a mid-priced strike earns their optimism without a fee.
- **Rule:** Each day, bid for no at its last price on each strike whose yes price is 30c to 70c with 2% of the bankroll, as a maker, and hold it to resolution.
- **Result:** Sharpe -1.47 and -22.3% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 43.3%; rejected.

## The claim

Takers in Bitcoin price markets buy yes more often than yes settles, and the makers who sell yes to them collect what Bartlett and O'Hara (2026) call a "YES-optimism tax". So a maker who bids for no on a mid-priced strike of Polymarket's monthly Bitcoin hit-price markets, at the no side's last traded price, earns more than the bill rate. It pays no fee, and its bid fills only when a taker buys yes through it.

## The mechanism

This is a revision of `polymarket-btc-monthly-yes-optimism-fade`, in its family. That unit bought no on the same strikes as a taker, and it was rejected: Sharpe -0.22 and -2.0% a year. Its no side won 50.7% of the time at a mean cost of 51.7c with the fee, so the no side won about as often as its price said. The taker's fee and the spread were the loss. Also, 1,066 of its 1,290 orders found no later taker who bought no, so they didn't fill.

This revision changes how the rule trades, not which strikes it trades:

- **It is the maker, not the taker.** The source's tax goes to the side that sells yes to the optimistic takers. A resting bid for no is that side. A taker who buys yes at a price above 1 less the bid trades through it.
- **It pays no fee.** Polymarket charges makers nothing (`costs.polymarket`). So the 1.80% of capital that the parent paid in fees is gone, and the half spread is earned, not paid.
- **Its fills come from the flow that the thesis is about.** The parent filled only after a taker bought no. This bid fills only after a taker buys yes, which the source says is the more common side.

Who loses: the takers who buy yes at mid prices, in the hope of a move that doesn't come.

The contrary evidence, known before this test:

- The same paper finds broad-based takers "close to calibrated". The parent's result agrees: the no side won about as often as its price said. So the maker's edge may be only the half spread.
- A bid fills when a taker buys yes through it. That taker may know that Bitcoin has just moved toward the strike. So the fills may be adversely selected, which is the subject of the source's title.
- Three maker revisions on Kalshi, `kalshi-fed-favourites-maker`, `kalshi-gdp-favourites-maker` and `kalshi-fed-final-week-maker`, were each rejected with a return a year below bills'.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its sample "spans the exchange's full operating history from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026 (published). Literature issue #1782 covers it.

## The exact rule

- **Markets:** each market of Polymarket's monthly Bitcoin hit-price series (`POLYMARKET-BTC-MONTHLY`, series `bitcoin-hit-price-monthly`), as in the parent.
- **When:** each day at 00:00 UTC, for each open market that closes within 31 days (`days_to_close: 31`).
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), bid for no. Outside that band, bid for nothing. These are the parent's parameters, unchanged.
- **Price:** the bid's limit is the no side's price at the market's last trade, that is 1 less the last yes price.
- **Size:** each bid spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a maker, at its limit, only at later trades in which a taker bought yes at a yes price strictly above 1 less the limit, for one day. It pays Polymarket's maker fee, which is zero. It buys a market at most once, and holds it to resolution.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero. That would say that the bids fill mostly when the yes buyer is right, so that adverse selection takes more than the half spread and the saved fee give.

## The test

`scripts/backtest.py polymarket-btc-monthly-no-maker` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`), with the parameters in the thesis, on Polymarket's `bitcoin-hit-price-monthly` series, from 3 October 2024 to 4 December 2026. The data are the stored pull that the parent read. No parameter was tried twice. The family now has 2 trials, so `scripts/backtest.py polymarket-btc-monthly-no-maker --family` also reran the parent, whose verdict stays rejected. The breakdown below comes from the same replay, with each fill recorded and no bill rate on idle cash. It is not a second trial.

## The result

**Rejected.** The bankroll lost 19.5% a year, against bills' +4.1% a year. Its Sharpe ratio was -1.46 and its drawdown 38.7% (`backtests/polymarket-btc-monthly-no-maker.json`). The mean excess over bills is below zero. The deflated Sharpe ratio is 0.002 against the level of 0.95, over 2 trials, and StepM doesn't reject a zero alpha. Of 1,290 bids, 212 filled, and no fee was paid. The mean gross exposure was 7.9%. The `after the source` check reports a Sharpe ratio of -1.59 over the 268 days after the source's sample end of 11 March 2026, against -0.99 over the 525 days before it.

The thesis did not hold. The maker did worse than the taker. 205 positions settled, at a mean cost of 49.0c a contract. Their no side won 48.3% of the time by count, but only 40.5% weighted by the contracts held. So the return on each dollar staked was -17.4%, against the parent's -4.1%, and the average position lost 5.4%. No few positions drove it: the 10 largest hold 7.6% of the money staked.

| Positions | Count | Mean cost | No won | Return on each dollar |
| --- | --- | --- | --- | --- |
| Markets closed by 11 March 2026 | 96 | 49.0c | 46.9% | -19.4% |
| Markets closed after it | 109 | 49.0c | 49.5% | -15.3% |
| The smaller half of fills by cost | 103 | 46.9c | 50.5% | -13.6% |
| The larger half of fills by cost | 102 | 50.2c | 46.1% | -19.5% |

This is adverse selection. A bid for no fills only when a taker buys yes through it, and the more yes that takers buy through the bid, the larger the fill. Those fills are the ones in which yes won most often. The trades can't show why. One reading is that a taker who buys yes through the bid has seen Bitcoin move toward the strike. Then the flow that fills the maker is informed, not optimistic. The saved fee, 1.7% of the starting capital in the parent, is small next to that loss. The result holds on both sides of the source's sample end. It agrees with the three Kalshi maker revisions, which were each rejected.

## What the unit did without

- **An order book.** The replay fills a bid only when a later trade goes through it, never at its own price from the front of the queue. Those fills through the bid are the most adversely selected ones. A bid that filled at its price, when Bitcoin hadn't moved, would show a different result. That needs a historical order book.
- **The strike's direction.** The stored markets keep no question text, so the result can't be split into upside and downside strikes.
- **A short sample.** The series starts in October 2024, so the test spans 26 months of one Bitcoin cycle.

## Literature

- Bartlett and O'Hara (2026): #1782, already open. No new source was read.
