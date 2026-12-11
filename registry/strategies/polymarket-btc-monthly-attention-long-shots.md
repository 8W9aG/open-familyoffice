# Buy the long shots of Polymarket's monthly Bitcoin markets while attention to Bitcoin runs high

Draw `draw-1211121643`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). So this unit trades the draw's monthly contract series, `POLYMARKET-BTC-MONTHLY`. No prediction-market strategy has read an attention series yet. This unit reads one that is registered: the daily views of English Wikipedia's Bitcoin article (`BTC-WIKI-VIEWS`, dataset `wikipedia-pageviews`). This thesis is committed before any code is written and before any backtest is run. Before it, I read the verdicts of the earlier units on this series, but no price, payout or page-view count.

## The claim

When attention to Bitcoin is abnormally high, Polymarket's monthly Bitcoin hit-price markets price the far strikes too low. So while the Bitcoin article's views over the last week run well above their recent median, buy yes on the strikes priced from 5c to 35c, as a taker who pays Polymarket's fee, and hold each contract to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market is one strike of a ladder, such as "Will Bitcoin reach $150,000 in March?" or "Will Bitcoin dip to $70,000 in March?". It resolves yes when Binance's BTC/USDT one-minute candle touches the strike in the month. So each one is a one-touch barrier option on Bitcoin, sold as a binary contract. The chance of a touch rises with the volatility that Bitcoin will have for the rest of the month.

- **Why attention matters.** Da, Engelberg and Gao (2011) find that abnormal search attention to a stock predicts a larger absolute abnormal return in the next week (Table III, `docs/literature/in-search-of-attention.md`). Attention comes before trading and before large moves. A spike in the views of the Bitcoin article marks a time when many new or returning traders look at Bitcoin, and Bitcoin moves more then.
- **Who loses.** The sellers of the far strikes, who hold the favourite no side. A trader on Polymarket who prices a strike from the move that Bitcoin had in the last weeks, and not from the attention that comes before a move, sells the touch too cheaply when attention rises. The rule buys from them.
- **Why it might fail.** The views of a Wikipedia article may follow Bitcoin's moves, and not come before them. Then a spike tells the market nothing that Bitcoin's own price didn't already show, and the touch is priced right. The long shots of this series can also be too dear at all times: the favourite–longshot bias says that cheap contracts win too rarely (`docs/literature/favourite-longshot-bias.md`). Then buying them loses, attention or not. And the rule doesn't know which strikes are above Bitcoin's price and which are below it, because a market's id names no strike. So it buys both the "reach" and the "dip to" long shots. It bets on a large move, not on its direction.

## The sources

- Da, Engelberg and Gao (2011), "In Search of Attention", *The Journal of Finance* 66(5), reviewed in `docs/literature/in-search-of-attention.md`. Its sample is from January 2004 to June 2008, and it was published in October 2011. Those dates are years before the first Polymarket month in this series, so the spec gives no `source` dates: all of the backtest is after them.
- The repo's `bitcoin-attention` (a candidate) times Bitcoin itself by the same page views, after Liu and Tsyvinski (2021). It reads a direction from attention. This unit reads a size of move.
- Earlier units on this series: `polymarket-btc-monthly-favourites` bought the favourites at 85c to 97c, and `polymarket-btc-monthly-yes-optimism-fade` bought no at 30c to 70c. Both were rejected. `polymarket-btc-monthly-taker-flow-fade` is in paper trade. None read anything but the contracts' trades.

## What the dependency graph says

No ticker report in `docs/tickers/` covers `POLYMARKET-BTC-MONTHLY`, `BTC-WIKI-VIEWS` or `BTC-USD`, and the graph's members don't include the Polymarket series or the page views. So the graph has no edge from the views to these markets. This rule uses no graph edge.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly`, each market one strike of one month's "What price will Bitcoin hit" event.
- Signal: the daily views of the Bitcoin article, as known at the decision. Abnormal attention is log(the mean of the last `recent` = 7 days) − log(the median of the `base` = 56 days before them), as in Da, Engelberg and Gao's Equation 1 with days in place of weeks. Attention is high when it is `abnormal` = log(1.25) or more: the last week's views are 25% or more above the median.
- Decision: once a day at 00:00 UTC, while attention is high, for each market that is open and closes within `days_to_close` = 31 days. Each market is bought at most once.
- Band: buy yes when the last traded yes price is from `low` = 5c to `high` = 35c.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, by the contract replay, at the prices of later trades on the same side, less the on-chain revert haircut. Polymarket's crypto taker fee is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. The benchmark is cash.

The parameters are set here, before the test, and are not tuned.

## The result expected, and what refutes it

Expected: the long shots bought while attention is high touch more often than their mean cost says, so the return on each dollar staked is above 0 after fees, and the bankroll beats bills. I expect a weak result: the long shots of this series may be too dear at all times, and attention may follow Bitcoin's moves.

The claim is refuted if the return on the money staked is at or below 0, if the mean excess return over bills is at or below 0, or if the harness rejects it.
