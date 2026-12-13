Draw `draw-1213043454`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`open_familyoffice/polymarket_prices.py`). `POLYMARKET-BTC-MONTHLY` is the draw's only monthly series with fewer than ten strategies, and no strategy on it reads Bitcoin's own price yet. So this unit trades it, with Coinbase's daily closes of Bitcoin (`coinbase-exchange`, `BTC-USD`) as the signal. This thesis was committed before any code was written or any test was run. Only the specs and the summaries of the six other units on this series were read first.

## The claim

While Bitcoin is calm, the far strikes of Polymarket's monthly Bitcoin hit-price markets are priced too high. When Bitcoin's realised volatility over the last 30 days is low against its volatility over the last year, buying no on a strike whose yes price is 5c to 35c, as a taker, earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market is one strike of a ladder, such as "Will Bitcoin reach $150,000 in March?" or "Will Bitcoin dip to $70,000 in March?". It is a one-touch barrier, and its chance of a touch rises with the volatility that Bitcoin will have for the rest of the month.

Volatility persists. Corsi (2009) finds that realised volatility over the last day, week and month together forecast the next day's, with weights that sum to about 0.9. So a calm month is likely to be followed by a calm month. If the traders who buy the far strikes price them from a typical month's volatility, or from the salient large moves that Bitcoin is known for, they overpay for a touch in a calm month. These takers are the losers. The favourite-longshot bias (`docs/literature/favourite-longshot-bias.md`) says that long shots are bought too dear in betting markets generally. This rule bets that the bias is largest when the long shot needs a move that the recent market doesn't give.

The contrary evidence, known before this test:

- `polymarket-btc-monthly-favourites` bought the side priced 85c to 97c, which was mostly the no side of a long shot, in all regimes. It made +0.5% a year, below bills. Its downside long shots, priced at about 9c, came true 14.3% of the time. A calm month can end in a crash.
- `polymarket-btc-monthly-attention-long-shots` bought the yes side of these long shots while attention to Bitcoin ran high, and lost 20.0% a year. That is consistent with this thesis, but it isn't the same test.
- Calm periods in Bitcoin have ended in sharp breaks, and the breaks hit every far strike on one side at once.

## The sources

- Corsi, F. (2009), "A Simple Approximate Long-Memory Model of Realized Volatility", *Journal of Financial Econometrics* 7(2), 174–196 (`docs/literature/corsi-har-rv.md`). Its data are on currencies, S&P 500 futures and Treasury bond futures, not Bitcoin, and their last days differ by series. So this unit sets no `source` dates, and the backtest isn't split at a source's date.
- The rule and its parameters are this unit's own, not a source's.

## What the dependency graph says

The graph has no edge into `POLYMARKET-BTC-MONTHLY`, and no ticker report covers it. So the thesis uses no graph edge.

## The exact rule

- **Markets:** each market of Polymarket's monthly Bitcoin hit-price series (`POLYMARKET-BTC-MONTHLY`).
- **When:** each day at 00:00 UTC, for each open market that closes within 31 days (`days_to_close: 31`).
- **Signal:** from Coinbase's daily closes of Bitcoin, as known then, the standard deviation of the last 30 daily log returns (`recent: 30`) and of the last 365 (`base: 365`). The rule trades only when the first is at most 0.8 times the second (`ratio: 0.8`). It doesn't trade when a close in the last 366 days is missing, or when the last close is more than 2 days old.
- **Order:** when the signal is on and the last traded yes price is from 5c to 35c (`low: 0.05`, `high: 0.35`), buy no.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker at later taker trades on the no side, and pays Polymarket's taker fee. It buys a market at most once, and holds it to resolution.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, and a return a year above bills'.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero after fees. That would say that the far strikes' prices already allow for a calm month, or that the touches after calm months cost more than the premium that the rule collects.
