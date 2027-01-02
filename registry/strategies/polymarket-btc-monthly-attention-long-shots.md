# Buy the long shots of Polymarket's monthly Bitcoin markets while attention to Bitcoin runs high

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1211121643`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). So this unit trades the draw's monthly contract series, `POLYMARKET-BTC-MONTHLY`. No prediction-market strategy has read an attention series yet. This unit reads one that is registered: the daily views of English Wikipedia's Bitcoin article (`BTC-WIKI-VIEWS`, dataset `wikipedia-pageviews`). This thesis is committed before any code is written and before any backtest is run. Before it, I read the verdicts of the earlier units on this series, but no price, payout or page-view count.

## In brief

- **Claim:** While attention to Bitcoin runs high, Polymarket's monthly Bitcoin markets price the far strikes too low.
- **Rule:** While the Bitcoin article's views over a week are 25% above their median, buy yes at 5c to 35c in each market's last 31 days, with 2% of the bankroll.
- **Result:** Sharpe -0.45 and -24.8% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 66.1%; rejected.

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
- Signal: the daily views of the Bitcoin article, as known at the decision. Abnormal attention is log(the mean of the last `recent` = 7 days) − log(the median of the `base` = 56 days before them), as in Da, Engelberg and Gao's Equation 1 with days in place of weeks. Attention is high when the last week's mean is `ratio` = 1.25 times the median or more: 25% or more above it.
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

## The test

`uv run python scripts/backtest.py polymarket-btc-monthly-attention-long-shots`, on 11 December 2026. The contract replay ran from 3 October 2024 to 11 December 2026, 800 days, and decided once a day at 00:00 UTC. The parameters are those of the thesis. Only the name of the threshold changed after the claim commit: the thesis called it `abnormal` = log(1.25), and the spec calls it `ratio` = 1.25. The rule is the same.

| Measure | Value |
| --- | --- |
| Verdict | rejected |
| Return a year | -20.0%, against bills' +4.1% |
| Total return | -38.7% |
| Sharpe | -0.35 |
| Maximum drawdown | 66.1% |
| Deflated Sharpe ratio | 0.312, against the level 0.95, over 1 trial |
| Mean gross exposure | 3.3% |
| Orders filled | 130 of 752, at later trades on the same side; fees 0.71% of the starting capital |
| StepM, excess after costs | failed; mean excess over cash -0.045% a day |

Attention was high on 182 of the 800 days, in 18 of the 27 months. The rule gave orders on 142 markets, and filled 130. Of the 130 positions, 18 won: 13.8%. The mean return on the cost of a position was -12.7%. The mean last yes price at the first order was 17.5c.

**The thesis did not hold.** The long shots bought while attention was high touched less often than their price said, not more.

A look at every settled market of the series shows why. It is descriptive, after the test, and it is not a trial. Take each market whose last yes price was from 5c to 35c at 00:00 UTC on some day of its last 31 days, at the first such day:

| Markets | Count | Touched | Share touched | Mean yes price |
| --- | --- | --- | --- | --- |
| All | 288 | 59 | 20.5% | 18.9c |
| First in the band on a day of high attention | 93 | 13 | 14.0% | 18.0c |
| First in the band on another day | 195 | 46 | 23.6% | 19.4c |

On the days with no high attention, these long shots touched more often than their price, before fees. On the days of high attention, they touched less often. So in these 27 months, a spike in the views of the Bitcoin article came after Bitcoin's large moves, and Bitcoin moved less in the rest of those months. The market's price was nearer the truth than the attention rule. Da, Engelberg and Gao's result is for stocks' weekly abnormal returns, and Wikipedia views of Bitcoin's article may peak after the news, not before it.

The sample is short: 27 months, and most of the markets ordered are in a few months (27 in November 2026, 16 in June 2026, 15 in September 2026). The months' outcomes are correlated across strikes, so the 130 positions are not 130 independent tests.

## What it did without

- **Strikes.** A market's id names no strike, so the rule can't tell a "reach" strike from a "dip to" strike, or measure how far a strike is from Bitcoin's price. It bets on a move of any direction at a price only.
- **A measure of attention that comes before the news.** Wikipedia views count readers who look Bitcoin up, often after a move. Search queries or social posts by the minute may come earlier.
- **The order book.** Fills are only at later taker trades on the same side, so 622 of the 752 orders were repeats on later days or never filled.

## Literature

The thesis rests on `docs/literature/in-search-of-attention.md` and `docs/literature/favourite-longshot-bias.md`, which the repo has reviewed, and on Liu and Tsyvinski (2021), which `bitcoin-attention` cites. This unattended run searched no new source, so it opened no literature issue.
