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
