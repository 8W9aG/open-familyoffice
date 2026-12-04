## The claim

Takers in Bitcoin price markets buy yes more often than yes settles. So the yes price of a mid-priced strike in Polymarket's monthly Bitcoin hit-price markets is too high, and its no side is too cheap. Buying no at a yes price from 30c to 70c, as a taker, and holding it to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Bartlett and O'Hara (2026) find that "traders systematically overbet YES in markets that predominantly settle NO". In their broad-based group, takers buy yes on 53.2% of trades (56.3% by volume), but only 38.4% of the markets settle yes (39.1% by volume). Crypto price markets are 303,336 of that group's 462,651 markets and 2.56 billion of its 4.04 billion contracts (their Table A.2). So the broad-based result is mostly a crypto result. A market that asks "does Bitcoin reach $X this month?" sells a cheap, salient bet on a move that crypto traders hope for. The takers who buy that yes at mid prices are the losers. The makers who sell it to them earn the "YES-optimism tax". A taker who buys no should earn a share of it too, if the price doesn't already show it.

Polymarket is a different venue from Kalshi, with a crypto-native, mostly retail public, and no interest on the money that a no position ties up for a month. Both may make the yes optimism larger there.

The contrary evidence, known before this test:

- The same paper finds broad-based takers "close to calibrated". A gap between the yes-buying rate and the yes-settlement rate isn't by itself a mispricing: a strike whose yes price is 30c should settle yes 30% of the time.
- `kalshi-macro-yes-optimism-fade` applied this rule to Kalshi's macro markets. It earned 9.8% on each dollar staked, but the average position lost 8.1%, and it was rejected.
- `polymarket-btc-monthly-favourites` found that in these same markets the favourites on downside strikes lost 5.9% a dollar, and those on upside strikes made 1.0%. That rule bought the extreme prices, not the mid prices that this rule buys.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its sample "spans the exchange's full operating history from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026 (published). The version read is dated 2 July 2026, at `https://conference.nber.org/conf_papers/f243677.pdf`. Literature issue #1782 covers it.

## The exact rule

- **Markets:** each market of Polymarket's monthly Bitcoin hit-price series (`POLYMARKET-BTC-MONTHLY`, series `bitcoin-hit-price-monthly`). Each market asks whether Bitcoin touches one strike, up or down, before the month ends.
- **When:** each day at 00:00 UTC, for each open market that closes within 31 days (`days_to_close: 31`), so for the whole of each monthly market's life.
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), buy no. Outside that band, buy nothing.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought no, and pays Polymarket's taker fee. It buys a market at most once, and holds it to resolution.
- **Benchmark:** cash.
- **Code:** none of its own. The module `open_familyoffice/strategies/polymarket_btc_monthly_yes_optimism_fade.py` uses the `step` of `kalshi_macro_yes_optimism_fade`, with this spec's parameters.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. That would say that a mid-priced strike's yes price already shows the takers' optimism, as the source's calibration finding says, or that the edge is smaller than a taker's fee and spread.
