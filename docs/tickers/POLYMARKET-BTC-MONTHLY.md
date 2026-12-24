---
ticker: POLYMARKET-BTC-MONTHLY
written: 2026-12-16T11:30:00Z
quarter: 2026Q4
data_through: 2026-12-15
driver: ""
summary: >-
  Polymarket's monthly markets on whether Bitcoin reaches, or falls to, a set of prices before
  the month ends. Our copy holds every trade and resolution from October 2024, but no order
  book, no daily price and no question text, so the site can't draw a price history and this
  report can't name a market's strike. Bitcoin's fall this quarter settled many strikes yes,
  and every strategy that trades these markets was rejected.
sources:
  - registry/tickers/POLYMARKET-BTC-MONTHLY.yaml
  - registry/datasets/polymarket.yaml
  - "Registry dataset polymarket, symbol series:bitcoin-hit-price-monthly and each of its 670 markets (3,476,587 trades from 2024-10-01 to 2026-12-16), read from the Modal Volume on 2026-12-16"
  - "Registry dataset coinbase-exchange, BTC-USD daily bars to 2026-12-12, from the local store on 2026-12-16"
  - open_familyoffice/data/markets/polymarket.py
  - open_familyoffice/betting/prediction_series.py
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_profile.py POLYMARKET-BTC-MONTHLY and scripts/ticker_news.py POLYMARKET-BTC-MONTHLY, run on 2026-12-16"
  - papers/polymarket-btc-monthly-taker-flow-fade/README.md
  - docs/literature/polymarket-market-selection.md
  - docs/literature/prediction-market-arbitrage.md
  - docs/literature/prediction-market-calibration.md
  - docs/literature/favourite-longshot-bias.md
  - docs/literature/kalshi-makers-takers.md
  - docs/literature/informed-trading-prediction-markets.md
  - docs/literature/prediction-markets-survey.md
  - docs/literature/crypto-wash-trading.md
---

## 1. What it is

`POLYMARKET-BTC-MONTHLY` is Polymarket's series `bitcoin-hit-price-monthly`
(`registry/tickers/POLYMARKET-BTC-MONTHLY.yaml`). Each month is one event, and each event is
a set of markets, one for each strike price. A market asks whether Bitcoin trades at its
strike before the event closes. Some strikes are above the price at the open ("reach") and
some below it ("dip to"), as the write-up of `polymarket-btc-monthly-favourites` says. A
yes share pays $1 if Bitcoin touches the strike, and a no share pays $1 if it doesn't.

- **A touch settles a market early.** In our copy, 255 of the 260 markets that settled yes
  settled more than a day before their close. So a market resolves yes soon after Bitcoin
  touches its strike, and it resolves no at the close.
- **The events.** Each monthly event opens on about the first day of its month. The series
  also holds one event for all of 2025, which opened on 30 December 2024. It holds one for
  all of 2026 too, which opened from 24 November 2025. Both closed or close on the year's last day.
- **The strikes.** An event had 6 to 25 strikes up to the June 2026 event. Polymarket adds
  some strikes after an event opens. From the July 2026 event it adds them through the whole
  month, and the events from July to December 2026 have 30 to 57.
- **The close.** Up to the June 2025 event, an event closed on the month's last day, at
  12:00 UTC (00:00 UTC in June 2025). From the July 2025 event, it closes at 04:00 or 05:00
  UTC on the next month's first day, which is midnight in New York.
- **Where it trades.** On Polymarket's international exchange, on Polygon, in USDC. The
  registry marks the venue as not regulated. The series has a field for each market, not a
  price, so it is a set of contracts and not one tradable price.
- **Costs.** `open_familyoffice/costs/costs.py` charges the model `polymarket-economics`: a taker
  pays 0.01 × C × p × (1 − p) and a maker pays nothing. Only markets listed from 5 March 2026
  pay, for their whole life. At 50c a taker pays 0.25c a share. Crypto markets listed from 5
  to 28 March 2026 paid 0.25 × C × (p(1 − p))², but no market of this series was listed then
  (#2513). Our copy has no quotes, so the
  spread is not known.
- **Tax.** No government that `open_familyoffice/costs/tax.py` models has guidance on prediction
  markets, so each regime takes the reading that charges tax. The US treats winnings as
  gambling income. The UK treats them as chargeable gains. Australia and New Zealand treat
  them as income.

## 2. Who runs it

The series is a set of contracts on one venue, so the venue that lists it runs it:
Polymarket (`registry/tickers/POLYMARKET-BTC-MONTHLY.yaml`). Polymarket writes each market's
rules. A market that UMA resolves can take 4 to 6 days when its resolution is disputed
(`registry/datasets/polymarket.yaml`). Our copy keeps a hash of each market's rules at its
start, so an edit shows as a new vintage. No market has more than one vintage, and no
resolution is marked as disputed.

## 3. The data

The source is the registered dataset `polymarket`, from Polymarket's public Data and Gamma
APIs with no key (`registry/datasets/polymarket.yaml`, `open_familyoffice/data/markets/polymarket.py`).

- **The series' bars are membership, not prices.** A bar of the series lists the markets
  that opened at its time, with each market's close as the field's value
  (`open_familyoffice/betting/prediction_series.py`). So `scripts/ticker_profile.py` finds no usable
  bars and prints no numbers block, and the site has no price chart for this ticker. The
  numbers in this report come from the markets' own bars in the Volume's copy, read on
  2026-12-16.
- **Trades.** Each trade is a bar at its own time. It holds the price of the outcome
  traded, the shares, whether it was a buy, and the outcome's index. Our copy has 3,476,587 trades in 670
  markets, from 1 October 2024 to 16 December 2026.
- **Resolutions.** A market's result is a bar at its resolution time, with the payout of yes
  and whether it was disputed. 614 markets have settled: 260 yes and 354 no. No payout is a
  fraction.
- **Point in time.** Trade and resolution times come from Polymarket. Each bar's `seen_at` is
  the time of the pull, which is after the bar's time.
- **Gaps and faults.**
  - There is no question text, so the data can't give a market's strike or say whether it
    is a "reach" or a "dip to" market. The write-ups of `polymarket-btc-monthly-yes-optimism-fade`
    and `polymarket-btc-monthly-no-maker` could not split their results by direction for this
    reason.
  - There is no order book and no quote. A rule fills only at later trades, so most taker
    orders in the units of section 6 found no fill.
  - The March 2025 event is not in our copy: one event closes on 28 February 2025 and the next
    on 30 April 2025.
  - Four markets are past their close with no resolution. Two are of the July 2025 event
    and one is of the November 2025 event, with no trades or one. The fourth closed on
    1 January 2026.
  - 14 markets have no trade.
  - The trades endpoint serves a fixed three-year window. Longer history needs an on-chain
    indexer (`registry/datasets/polymarket.yaml`).
  - The venue is not regulated. `../literature/crypto-wash-trading.md` found much wash
    trading on unregulated crypto exchanges, so treat the volume here with care.
- **Better data.** A historical order book, and each market's question text with its strike
  and direction. The `wanted` entries of the units in section 6 ask for the order book and
  for Bitcoin's minute bars.

## 4. How it behaves

There is no numbers block, so this section describes the trades and resolutions. These
numbers describe the history. They do not test any hypothesis.

- **Activity.** Our copy counts these trades and shares each year, with the dollars at the
  trade price:

  | Year | Trades | Shares | Dollars | Share of trades that bought yes or sold no |
  |---|---|---|---|---|
  | 2024 (from October) | 192,797 | 81.4 million | 42.8 million | 0.46 |
  | 2025 | 1,354,200 | 521.8 million | 281.8 million | 0.35 |
  | 2026 (to 16 December) | 1,929,590 | 706.1 million | 348.6 million | 0.45 |

  The busiest quarter was the first of 2026, with 931,629 trades and 361.9 million shares.
  The third and fourth quarters of 2026 had about a quarter of that. A monthly event's
  shares rose from 5.0 million (October 2024) to 121.3 million (February 2026). They then
  fell to 17 to 28 million for the events from August to November 2026. The 2025 yearly event alone
  had 118.1 million shares.
- **How often strikes were touched.** Of the monthly events' 569 settled markets, 229 settled
  yes. The share rose in 2026 as the events added strikes near the price: from August to
  November 2026, 106 of 190 markets settled yes.
- **Calibration at a fixed time after the open.** The table takes each monthly market
  that settled, but not in its first 3 days. It groups them by their last trade 3 days after
  the open, and gives the share that settled yes:

  | Last yes price, day 3 | Markets | Mean price | Settled yes |
  |---|---|---|---|
  | 0c to 10c | 211 | 3.0c | 3.8% |
  | 10c to 50c | 149 | 26.1c | 25.5% |
  | 50c to 90c | 76 | 66.7c | 69.7% |
  | 90c to 100c | 2 | 90.5c | 100% |

  The bands won about as often as their prices said. This matches the units in section 6,
  which found no large bias at any price.
- **Large moves.** A strike's price moves with Bitcoin. In the `coinbase-exchange` daily bars,
  Bitcoin closed at $60,790 on 1 October 2024 and at its high of $124,720 on 6 October 2025.
  It then fell to $58,524 at the end of June 2026 and rose to $86,507 on 4 October 2026. Then
  it fell to $43,021 on 5 December 2026. Bitcoin touched most strikes in the months of large
  moves. It touched 12 of 21 in the October 2025 event, and 35 of 57 in the November 2026
  event.
- **Market conditions and the dependency graph.** The dependency graph has no edge to or
  from `POLYMARKET-BTC-MONTHLY` (`registry/graphs/all.json`), because the series has no
  price. `gdelt` has no series for it.

## 5. What drives it

- **Bitcoin's path.** A market settles yes when Bitcoin touches its strike, so its fair price
  is the chance of a touch before the close. That chance rises with Bitcoin's volatility and
  the time left, and falls with the distance to the strike. The contract replay gives a rule
  only the contracts' trades, so the units in section 6 could not compare a price with that
  chance. `polymarket-btc-daily-fair-value` did this on the daily markets, and was rejected.
- **The favourite–longshot bias.** `../literature/favourite-longshot-bias.md` and
  `../literature/kalshi-makers-takers.md` find that cheap contracts win too rarely. Takers
  lose more than makers. `../literature/prediction-market-calibration.md` finds that far from
  resolution, prices underprice favourites because traders don't want to lock up money.
  `../literature/prediction-markets-survey.md` gives the general case.
- **Who trades.** `../literature/polymarket-market-selection.md` finds a few Polymarket
  traders with skill that persists. Copying their trades paid in early 2025, but by late
  2025 the gain was gone within seconds. `../literature/informed-trading-prediction-markets.md`
  warns that a resting order fills most often when an informed trader takes it. The result
  of `polymarket-btc-monthly-no-maker` fits that warning.
- **Prices that don't add up.** `../literature/prediction-market-arbitrage.md` finds that
  Polymarket's prices are often inconsistent, mostly within single markets. In this series,
  a higher "reach" strike can't be more likely than a lower one. Without the strikes, our
  copy can't test that.
- **Adverse selection on Kalshi.** Bartlett and O'Hara (2026) is the open review #1782.

## 6. What the project knows

Every unit that trades these markets has the verdict **rejected**. The figures are from
`backtests/<id>.json`, for October 2024 to December 2026. Each rule stakes 2% of the bankroll
on each bet.

| Unit | What it does | Sharpe | A year | Drawdown | Verdict |
|---|---|---|---|---|---|
| `polymarket-btc-monthly-favourites` | Buy a side at 85c to 97c as a taker | −0.16 | +0.5% | 19.9% | rejected |
| `polymarket-btc-monthly-yes-optimism-fade` | Buy no at a yes price of 30c to 70c | −0.20 | −1.5% | 19.3% | rejected |
| `polymarket-btc-monthly-no-maker` | The same, as a maker | −1.42 | −19.2% | 38.7% | rejected |
| `polymarket-btc-monthly-calm-long-shot-fade` | Buy no on far strikes while Bitcoin is calm | −1.06 | −10.1% | 25.0% | rejected |
| `polymarket-btc-monthly-attention-long-shots` | Buy far strikes while Bitcoin's page views are high | −0.34 | −19.9% | 66.1% | rejected |
| `polymarket-btc-monthly-taker-flow-fade` | Buy the side that a week's takers didn't | +1.16 | +13.9% | 4.7% | rejected |
| `polymarket-btc-weekly-momentum` | Follow a week's move of 15c | +0.03 | +2.7% | 29.6% | rejected |

No portfolio holds these units.

**What failed, and why.** The write-ups give these reasons:

- The prices were about right. In `polymarket-btc-monthly-yes-optimism-fade`, no won 50.7% of
  the time at a mean cost of 51.7c, so the fee and the spread were the loss. In
  `polymarket-btc-monthly-favourites`, favourites won 89.5% of the time at 90.8c. Its small
  gain came from one stale print on 1 February 2025.
- The maker variant was worse than the taker. Its bids filled when takers bought yes through
  them, and those fills were the ones where yes won most often.
- `polymarket-btc-monthly-taker-flow-fade` earned +13.9% a year with a drawdown of 4.7%, on
  few positions. Its family holds four trials with the Kalshi rules, and its deflated Sharpe
  ratio is 0.871 over them, under the level of 0.95. Its paper is
  `../../papers/polymarket-btc-monthly-taker-flow-fade/README.md`.
- No rule could see Bitcoin's price beside the contracts' trades, except through a filter, and
  no rule could see a market's strike.

Two draws on these markets are open, with no verdict yet: #3100 buys a side at its five-day
low, and #3104 fades quiet-hour jumps. This is the first research draw on the ticker.

## 7. This quarter

### The quarter's news

From 1 October to 00:33 UTC on 16 December 2026, our copy has trades on 77 days. Across all
the series' markets, it has 235,319 trades, 97.0 million shares and $43.5 million at the
trade price. The
share of trades that bought yes or sold no was 0.48. Our copy holds no news for these days,
so this section gives what the trades and Bitcoin's daily bars show.

- **Bitcoin fell by half.** In the `coinbase-exchange` daily bars, Bitcoin closed at $86,507
  on 4 October, $64,117 on 14 November and $59,540 on 30 November. On 3 to 5 December it
  fell to a low of $40,788 and closed at $43,021 on 5 December. It closed at $47,606 on
  12 December.
- **Resolutions.** The September event (closed 1 October) settled 20 of its 39 markets yes.
  The October event settled 27 of 46 yes, and the November event 35 of 57. In the December event, 23 of
  50 markets have settled yes by 15 December, 17 of them from 2 to 10 December. In the 2026
  yearly event, strikes were touched on 13, 14 and 20 November and on 3, 4 and 5 December.
  The touches on these dates fit the falls in Bitcoin's bars, so they were most likely "dip
  to" strikes. The data can't confirm the direction.
- **The busiest days.** By shares, the busiest days were 3 December (5.8 million), 4 December
  (4.4 million) and 5 December (4.0 million). Next were 14 November (3.2 million), 30 November
  (3.1 million) and 21 November (3.0 million). Each of them is a day of a large fall in
  Bitcoin's bars, or the last day of an event. Bitcoin trades at all hours, so a fall at
  any hour reaches the markets in the same hour.
- **Sentiment.** Not applicable. `gdelt` has no series for this ticker
  (`scripts/ticker_news.py POLYMARKET-BTC-MONTHLY`).

### Ahead

- **Closes.** The December 2026 event and the 2026 yearly event both close on 1 January 2027
  at 05:00 UTC. The December event has 27 open markets. Their last yes prices run from 0.2c
  to 78c, and 7 of them are above 15c. The yearly event has 25 open markets, all but one
  below 17c, and the highest at 46c.
- **The next events.** Each monthly event in our copy opened on about its month's first
  day, so the January 2027 event should open on about 1 January 2027. Our copy holds no
  market of a 2027 yearly event yet. The 2026 yearly event first appears on 24 November 2025.
- **The fee.** Every market listed from 5 March 2026 pays the taker fee, so all the new
  events will.

## 8. Ideas

These ideas come from a read of the full history to `data_through`. Each is a hypothesis
to test, not an edge.

- **A touch price from Bitcoin's volatility.** Rule: each day, find each strike's chance of a
  touch before the close. Use Bitcoin's price, its 30-day volatility and the time left, with
  the reflection formula for a driftless walk. Buy the side whose price is 5c or more below
  that chance, as a taker, with 2% of the bankroll. This needs the strike, so the fetcher
  must store the question text first. Source: section 5 here, the "what it had to do
  without" of `polymarket-btc-monthly-favourites`, and `polymarket-btc-daily-fair-value`.
  Refuted if the return on each dollar staked after fees is at or below 0, or the bankroll
  earns at or below bills. `data_through: 2026-12-15`.
- **Strikes added during the month.** From the July 2026 event, Polymarket adds strikes
  through the month. Rule: take only the strikes added
  after the event's first day. In a strike's first week, after 85% of the takers' shares
  bought one side, buy the other side, as in `polymarket-btc-monthly-taker-flow-fade`. Count it as a trial in that family.
  Source: section 1 here and `../../papers/polymarket-btc-monthly-taker-flow-fade/README.md`.
  Refuted if the return on each dollar staked after fees is at or below 0, or by fewer than
  30 settled positions. `data_through: 2026-12-15`.
- **The yearly events as a holdout.** The family of `polymarket-btc-monthly-taker-flow-fade`
  was tuned on monthly and Kalshi markets. Rule: run the same rule, with no change, only on
  the 2025 and 2026 yearly events. Source: section 6 here. Refuted if the return on each
  dollar staked after fees is at or below 0. `data_through: 2026-12-15`.
- **Data first.** Store each market's question text, so that its strike and direction are
  known, in `open_familyoffice/data/markets/polymarket.py`. Then split the results of section 6 into
  "reach" and "dip to" strikes. Source: section 3 here and the write-ups of
  `polymarket-btc-monthly-yes-optimism-fade` and `polymarket-btc-monthly-no-maker`. Refuted if
  the two directions give the same result in every unit. `data_through: 2026-12-15`.
