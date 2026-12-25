# Buy a side of Polymarket's monthly Bitcoin hit-price markets at its five-day low, and sell it five days later

Draw `draw-1215042959`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size and no side, which the contract replay cannot fill (`open_familyoffice/polymarket_prices.py`, `open_familyoffice/event_contracts.py`). `POLYMARKET-BTC-MONTHLY` is the draw's next suggested ticker, with only seven existing strategies and only one at a weekly horizon (`polymarket-btc-weekly-momentum`). No Polymarket strategy in the registry yet exits before settlement (`Order.hold`), and none has tested Dujava's (2026) rolling-minimum dip-bounce rule on Polymarket, the venue of Dujava's study. This thesis was written and committed before any code was written or any test was run.

## The claim

In Polymarket's monthly Bitcoin hit-price markets, a side whose price has just fallen to its five-day low tends to bounce over the next five days. Buying that side at 15c to 85c as a taker and selling it five days later (or holding to resolution if the market closes first) earns a positive return on each dollar staked after fees and beats Treasury bills.

## The mechanism

Each market of `POLYMARKET-BTC-MONTHLY` is one strike of a monthly ladder, such as "Will Bitcoin reach $150,000 in March?" or "Will Bitcoin dip to $70,000 in March?". It is a one-touch barrier option on Bitcoin that settles yes if Binance's BTC/USDT one-minute candle touches the strike during the month.

- **Why it should earn money, and who loses.** In thin binary markets, a multi-day low is often pushed by impatient retail takers who chase recent spot moves or dump positions into a shallow book. Dujava (2026) finds that buying Polymarket binary contracts at their X-day rolling minimum and selling Y days later beats buy-and-hold, and that under a 0.1% aggressive-order cost only the slower 5-day hold (`Y = 5`) kept a positive return. Bürgi, Deng and Whelan (2025) likewise find that takers overpay for immediacy in prediction markets. On `POLYMARKET-BTC-MONTHLY`, `polymarket-btc-monthly-taker-flow-fade` already found that fading a week of crowded taker buying produced positive returns on a small sample (28 positions), suggesting that short-term order pressure moves these strikes away from fair value. Here, buying as a taker avoids the adverse-selection bias of resting a limit bid at the low (which only fills when a seller trades through the low and keeps pushing the price down, as happened in `kalshi-dip-bounce`). Moreover, Polymarket's `polymarket-economics` venue charged no taker fee before 6 March 2026 and charges `0.01 × C × p × (1 − p)` thereafter, one-seventh of Kalshi's taker fee, so taker execution faces much smaller fee drag than on Kalshi. The losers are the impatient sellers who push a strike to a five-day low and the buyers who pay up when the price reverts over the next week.
- **Why it might fail (contrary evidence known before this test).**
  - A monthly Bitcoin hit-price strike is a one-touch barrier driven by an underlying asset that trades continuously on deep spot and futures venues. A five-day low in a strike often reflects a genuine move in Bitcoin away from the strike, or pure time decay as the remaining days in the month shrink and a touch becomes less likely. Buying a strike that fell because Bitcoin moved away or time elapsed buys a deteriorating option, not a liquidity dip.
  - On Kalshi's macro markets, every rule in the repo's dip-buying family (`kalshi-hourly-dip-buy`, `kalshi-quiet-dip-buy`, `kalshi-quiet-dip-maker`, `kalshi-dip-bounce`) was rejected. In particular, `kalshi-dip-bounce` lost 15.7% per dollar on its 5-day exits.
  - Bixhili (2026) finds that naive mean-reversion rules lose heavily on 244 Kalshi markets both before and after fees and spreads, arguing against Dujava's three-contract result.
  - Selling as a taker after five days pays the bid-ask spread twice (entering on a taker buy and exiting on a taker sale), and in thin strikes a five-day exit may face no bid or a wide spread.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, 17 April 2026, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its data run to 1 January 2026 (`sample_end: 2026-01-01`), and it was published on 17 April 2026 (`published: 2026-04-17`). Its rule buys a binary contract at or below its X-day rolling minimum (`X ∈ {5, 10, 20}`) and sells after Y days (`Y ∈ {1, 2, 3, 5}`). Under aggressive-order costs (0.1% per trade), only the slowest `Y = 5` hold kept positive returns. This unit fixes `X = 5` and `Y = 5` in advance (one trading week for both lookback and hold, appropriate for ~30-day monthly contracts) without tuning on the data. The backtest is split at `2026-01-01` for the `after the source` check.
- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`, on taker overpaying and liquidity provision in prediction markets.
- Bixhili, C. (2026), "Contract-Level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante", SSRN 7673098, reviewed in `docs/literature/kalshi-contract-efficiency.md`, as counter-evidence showing naive mean-reversion losing on Kalshi.
- Prior related repo units on Kalshi: `kalshi-hourly-dip-buy`, `kalshi-quiet-dip-buy`, `kalshi-quiet-dip-maker`, and `kalshi-dip-bounce`, all rejected on Kalshi macro markets (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS`). `kalshi-dip-bounce` noted that it had to do without Polymarket, Dujava's venue.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-MONTHLY`, and no ticker research report in `docs/tickers/` covers it. So this thesis uses no graph edge.

## The exact rule

- **Markets:** each open market of `POLYMARKET-BTC-MONTHLY` (Polymarket's `bitcoin-hit-price-monthly` series).
- **When:** each day at 00:00 UTC (`horizon: weekly`), for each open market that closes within `days_to_close = 31` days and has its last trade within `fresh = 1` day (24 hours) of the decision.
- **Rolling low:** read the yes prices of all trades in the prior window from `lookback = 5` days before the decision up to strictly before `fresh = 1` day before the decision (`[at - 5d, at - 1d)`). Require at least one trade in that prior window. Round prices to the cent (`round(price, 2)`). Let `now` be the rounded yes price of the market's last trade, `low_yes` the rounded minimum yes price in the prior window, and `high_yes` the rounded maximum yes price in the prior window:
  - If `now <= low_yes` and `now < high_yes`, the yes side is at its five-day low (having traded strictly higher earlier in the window): choose `YES`.
  - Else if `now >= high_yes` and `now > low_yes`, the no side (`1 - now`) is at its five-day low (having traded strictly higher earlier in the window): choose `NO`.
  - Otherwise (including a flat market where `low_yes == high_yes == now`), do not trade.
- **Price band:** trade only if the chosen side's rounded last price is from `low = 0.15` to `high = 0.85` (15c to 85c).
- **Order and exit:** buy the chosen side as a taker (`limit = None`) with `stake = 0.02` (2% of the bankroll per market), and set `hold = 5` days so `open_familyoffice/event_replay.py` starts selling the position as a taker five days after its last fill (or holds to resolution if the market closes before then). Each market is bought at most once. Each fill pays Polymarket's `polymarket-economics` taker fee (0 before 6 March 2026; `0.01 × C × p × (1 − p)` from 6 March 2026) and takes Polymarket's on-chain revert haircut (`REVERT_HAIRCUT`).
- **Benchmark:** cash (three-month Treasury bills).

## The result expected, and what refutes it

Expected: if impatient order flow creates short-term price dislocations in monthly Bitcoin barrier strikes that revert over a week, the five-day exit earns a positive return per dollar staked after fees and beats bills, both overall and after `2026-01-01`. Given the contrary evidence from Kalshi's dip family, Bixhili (2026), and barrier time decay, I expect the effect to be weak or negative.

Refuted: a return per dollar staked at or below 0 after fees, a bankroll return at or below Treasury bills, or a negative mean excess return after Dujava's `sample_end` of `2026-01-01`. That would show that five-day lows in Polymarket's monthly Bitcoin markets reflect information or barrier decay rather than mean-reverting liquidity dips.
