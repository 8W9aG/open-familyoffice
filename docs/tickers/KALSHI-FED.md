---
ticker: KALSHI-FED
written: 2026-12-14T04:16:07Z
quarter: 2026Q4
data_through: 2026-12-14
driver: ""
summary: >-
  Kalshi's markets on the Fed's target rate: each one pays $1 if the upper bound of the fed
  funds target is above a threshold after one FOMC meeting. Our copy holds every trade and
  every settlement of 53 meetings from July 2021, but no order book and no daily price, so
  the site can't draw a price history for it. The markets settled to two hikes this quarter
  and, from their last trades, price a third in January 2027. Every strategy and portfolio
  that trades these markets was rejected.
sources:
  - registry/tickers/KALSHI-FED.yaml
  - registry/datasets/kalshi.yaml
  - "Registry dataset kalshi, series KXFED and each FED- and KXFED- market (660 markets, trades from 2021-07-02 to 2026-12-14), read from the Modal Volume on 2026-12-14"
  - open_familyoffice/data/markets/kalshi.py
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/data/macro/fomc.py
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - "scripts/ticker_profile.py KALSHI-FED and scripts/ticker_news.py KALSHI-FED, run on 2026-12-14"
  - docs/literature/kalshi-makers-takers.md
  - docs/literature/prediction-market-calibration.md
  - docs/literature/favourite-longshot-bias.md
  - docs/literature/prediction-markets-survey.md
  - docs/literature/informed-trading-prediction-markets.md
  - docs/literature/kalshi-contract-efficiency.md
  - docs/literature/pre-fomc-drift.md
---

## 1. What it is

`KALSHI-FED` is Kalshi's series of Fed rate decision markets, `KXFED`, with the earlier
markets whose tickers start `FED-` (`registry/tickers/KALSHI-FED.yaml`). Each market is one
threshold of the upper bound of the fed funds target after one FOMC meeting. A market's
ticker gives the meeting and the threshold. For example, `KXFED-26DEC-T4.00` asks whether the
upper bound is above 4.00% after the December 2026 meeting. A yes contract pays $1 if so,
and a no contract pays $1 if not.

- **The ladder.** One meeting has a ladder of thresholds, 25 basis points apart. The
  ladder grew from one threshold in 2021 to 15 in 2023. It has 11 thresholds from March 2025 to
  December 2026, and 25 (0.00% to 6.00%) for each meeting from January 2027.
- **Close and settlement.** A market closes a few minutes before the statement. The
  December 2026 markets closed at 18:55 UTC on 9 December, and settled at 19:12 UTC. From
  December 2024, the markets settle within about 20 minutes of the statement. Before that
  they settled hours later. Most 2024 markets settled at about 08:07 UTC on the next day.
- **Where it trades.** On Kalshi, which the registry marks as a regulated venue. The
  series has a field for each open market, not a price, so it is a set of contracts and not
  one tradable price.
- **Costs.** A taker pays 0.07 × C × P × (1 − P) dollars and a maker 0.0175 × C × P ×
  (1 − P), rounded up to the cent on each order (`open_familyoffice/costs/costs.py`). The fee is
  largest at 50c. At a price of 95c a taker pays about 0.3c a contract before the rounding. Our copy has no
  quotes, so the spread is not known.
- **Tax.** No government that `open_familyoffice/costs/tax.py` models has guidance on prediction
  markets, so each regime takes the reading that charges tax. The US treats winnings as
  gambling income. 90% of the losses deduct, up to the winnings, and only when the
  taxpayer itemizes. The UK treats them as chargeable gains. Australia and New Zealand
  treat them as income.

## 2. Who runs it

The series is a contract on an exchange, so the exchange that lists it runs it: Kalshi
(`registry/tickers/KALSHI-FED.yaml`). Kalshi writes the rules of each market. Our copy keeps
a hash of each market's rules text at its open, so an edit to the rules shows as a new
vintage (`registry/datasets/kalshi.yaml`). No market in our copy has more than one vintage
of its rules. The FOMC sets the rate that settles the markets, and its calendar is in
`open_familyoffice/data/macro/fomc.py`.

## 3. The data

The source is the registered dataset `kalshi`, from Kalshi's public API with no key
(`registry/datasets/kalshi.yaml`, `open_familyoffice/data/markets/kalshi.py`).

- **The series' bars are membership, not prices.** A bar of `KXFED` lists the markets that
  opened at its time, with each market's close time as the field's value. So
  `scripts/ticker_profile.py` finds no usable bars and prints no numbers block. The site has
  no price chart for this ticker either. The numbers in this report come from the markets'
  own trade and settlement bars in the Volume's copy, read on 2026-12-14.
- **Trades.** Each trade is a bar at its own time, with the yes price in dollars, the
  number of contracts and whether the taker bought yes. Our copy has 233,708 trades from
  2 July 2021 to 14 December 2026.
- **Settlements.** A market's result is a bar at its settlement time, with the payout of a
  yes contract. 435 of the 660 markets are settled. The other 225 are the nine meetings
  from January 2027 to January 2028, with 25 thresholds each.
- **Point in time.** Trade and settlement times come from Kalshi. But each bar's `seen_at`
  is the time of the pull, because the fetcher reads the whole history again. Kalshi moves
  settled markets to a historical tier, and the fetcher reads both tiers.
- **Gaps and faults.**
  - There is no order book and no quote. A rule that fills at a trade price can't know the
    spread or whether a resting order would have filled.
  - Kalshi's 1-minute to daily candles exist, but the fetcher doesn't read them.
  - The July 2022 meeting has two event tickers. `FED-22JUL` has nine thresholds and
    `FED-22JULY` adds 2.25% and 2.50%. A rule that groups by meeting name must join them.
  - Thresholds before 2023 are written without a fixed decimal, such as `T0.5` and
    `T1`, and later ones as `T0.50` and `T1.00`.
  - Trading in 2021 was thin: 347 trades in four markets.
- **Better data.** An order book history, or Kalshi's candles with bid and ask closes,
  would show the spread and the cost of a maker's wait. The `wanted` entries of the units in
  section 6 ask for these.

## 4. How it behaves

There is no numbers block, so this section describes the trades and settlements. These
numbers describe the history. They do not test any hypothesis.

- **Activity grew.** Our copy counts these trades and contracts each year:

  | Year | Trades | Contracts | Dollars at the yes price | Share of takers who bought yes |
  |---|---|---|---|---|
  | 2021 | 347 | 22,519 | 3,320 | 0.41 |
  | 2022 | 31,683 | 6,351,928 | 3,354,432 | 0.56 |
  | 2023 | 24,027 | 8,539,124 | 4,221,311 | 0.54 |
  | 2024 | 11,194 | 9,799,286 | 6,667,041 | 0.54 |
  | 2025 | 59,241 | 16,583,719 | 10,575,151 | 0.50 |
  | 2026 | 107,216 | 21,478,630 | 6,360,651 | 0.57 |

  2026 has the most contracts, but less money at the yes price than 2025. More of 2026's
  contracts traded at low yes prices. The May 2025 meeting alone has 35,337 trades and 6.7
  million contracts, the most of any meeting.
- **The rate path that the markets settled to.** The highest threshold that settled yes
  gives the upper bound. The markets settled to the hikes of 2022 and 2023. The upper
  bound was 5.50% from July 2023 to July 2024, and cuts followed from September 2024. The bound
  was 3.75% from December 2025 to July 2026. Then the markets settled to a hike to 4.00% in
  September 2026, a hold in October, and a hike to 4.25% in December.
- **Calibration at two horizons.** The table groups each settled market by its last trade
  before a horizon, and gives the share that settled yes:

  | Last price | 1 day before: markets | won | 30 days before: markets | won |
  |---|---|---|---|---|
  | 0c to 10c | 161 | 0.0% | 141 | 0.7% |
  | 10c to 90c | 9 | 56% | 34 | 44% |
  | 90c to 100c | 257 | 100% | 246 | 100% |

  Most thresholds are far from the rate, so most markets trade near 0c or 100c. A
  favourite above 90c won every time in our copy, and a longshot below 10c almost never
  won. Only a few markets a meeting are in doubt, and they decide most of the gains and
  losses. The middle band holds too few markets to say if the prices were calibrated.
- **Large moves.** A threshold's price moves most when the data before a meeting changes
  the expected decision. In September 2026, the price of "above 3.75%" was 26c a month
  before the meeting, 57c a week before and 87c a day before. The market then settled yes.
  In 2022, as the next section says, the far markets were slow to price the speed of the
  hikes.
- **Market conditions and the dependency graph.** The dependency graph has no edge to or
  from `KALSHI-FED` (`registry/graphs/all.json`), because the series has no price. `gdelt`
  has no series for it.

## 5. What drives it

- **The policy rate and the data before each meeting.** A market's price is the
  probability that traders give to a decision. Inflation, payrolls and the Fed's own
  communication change it. The other Kalshi series in the registry, `KALSHI-CPI` and
  `KALSHI-PAYROLLS`, are markets on those releases.
- **The favourite–longshot bias.** `../literature/kalshi-makers-takers.md` finds that
  across Kalshi, cheap contracts win too rarely and dear ones slightly too often. Takers
  lose much more than makers, and the bias weakens in 2025.
  `../literature/prediction-market-calibration.md` finds that far from resolution, prices
  underprice favourites because traders don't want to lock up money.
  `../literature/favourite-longshot-bias.md` explains the bias by misjudged probabilities,
  and `../literature/prediction-markets-survey.md` gives the general case.
- **Informed flow near news.** `../literature/informed-trading-prediction-markets.md` warns
  that in a thin market near news, a resting order fills most often when an informed
  trader takes it. A maker rule on these markets near a release meets that risk.
- **Price rules.** `../literature/kalshi-contract-efficiency.md` finds that contrarian and
  momentum rules on Kalshi lose money, because the prices already forecast well. That paper
  leaves out the Fed markets, so it doesn't test them directly.
- **The FOMC drift in stocks.** `../literature/pre-fomc-drift.md` finds stocks rise in the
  24 hours before a statement. It says nothing about the price of these contracts.
- **The term premium in fed funds futures.** Piazzesi and Swanson (2008) find that futures
  priced the policy rate too high, more when employment growth was weak.
  `kalshi-fed-employment-premium` tested this on Kalshi. #2316 is the open review of the
  paper.

## 6. What the project knows

Every unit that trades these markets has the verdict **rejected**. The bankroll returns are
close to bills' +3.7% a year, because each rule stakes a few percent at a time. The Sharpe
ratios are from `backtests/<id>.json`.

| Unit | What it does | Sharpe | Verdict |
|---|---|---|---|
| `kalshi-fed-far-favourites` | Buy the favourite 100 to 30 days before the meeting | +0.06 | rejected |
| `kalshi-fed-long-dated-favourites` | Buy far favourites, held longer | +0.37 | rejected |
| `kalshi-fed-final-week-favourites` | Buy favourites in the last week | +0.33 | rejected |
| `kalshi-fed-final-week-maker` | The same, as a maker | −0.21 | rejected |
| `kalshi-fed-favourites-maker` | Favourites as a maker | −0.49 | rejected |
| `kalshi-fed-blackout-favourites` | Favourites in the FOMC blackout | −0.21 | rejected |
| `kalshi-fed-blackout-deep-favourites` | Deeper favourites in the blackout | −0.26 | rejected |
| `kalshi-fed-blackout-resting-favourites` | Resting orders in the blackout | +0.25 | rejected |
| `kalshi-fed-bill-lead` | Follow a 15 bp move in 3-month bills | +0.23 | rejected |
| `kalshi-fed-employment-premium` | Buy no when employment growth is weak | +0.05 | rejected |
| `kalshi-strike-ladder-arbitrage` | Trade a ladder that breaks its order | 0.00 | rejected |
| `kalshi-ladder-arbitrage` | The same, a wider rule | −0.19 | rejected |
| `kalshi-ladder-maker-arbitrage` | The same, as a maker | −0.45 | rejected |
| `kalshi-momentum` | Follow a move of the price | +0.02 | rejected |
| `kalshi-far-momentum` | Momentum in far markets | +0.56 | rejected |
| `kalshi-weekly-vwap-momentum` | Weekly momentum at the VWAP | +0.07 | rejected |
| `kalshi-daily-reversal` | Fade a daily move | −0.07 | rejected |
| `kalshi-daily-vwap-reversal` | Fade a daily move at the VWAP | +0.51 | rejected |
| `kalshi-quiet-day-vwap-reversal` | The same, on days with no release | +0.75 | rejected |
| `kalshi-hourly-jump-fade` | Fade an hourly jump | +0.02 | rejected |
| `kalshi-jump-fade-maker` | The same, as a maker | −0.39 | rejected |
| `kalshi-dip-bounce` | Buy a dip | −1.02 | rejected |
| `kalshi-hourly-dip-buy` | Buy an hourly dip | −0.56 | rejected |
| `kalshi-quiet-dip-buy` | Buy a dip on a quiet day | −0.25 | rejected |
| `kalshi-quiet-dip-maker` | The same, as a maker | +0.19 | rejected |
| `kalshi-taker-flow-fade` | Fade the takers' flow | +0.27 | rejected |
| `kalshi-taker-flow-fade-favourite` | The same, on the favourite | +0.51 | rejected |
| `kalshi-taker-flow-fade-maker` | The same, as a maker | +0.22 | rejected |
| `kalshi-large-taker-follow` | Follow a large taker | −0.95 | rejected |
| `kalshi-macro-yes-optimism-fade` | Sell yes where takers buy yes | +0.45 | rejected |
| `kalshi-macro-yes-optimism-maker` | The same, as a maker | +0.14 | rejected |
| `kalshi-macro-yes-optimism-early-maker` | The same, early | +0.51 | rejected |

The portfolios `kalshi-daily-rules-equal`, `kalshi-daily-fade-optimism-far-favourites-invvol`,
`kalshi-quarterly-far-fed-equal`, `kalshi-weekly-favourites-equal`,
`kalshi-weekly-favourites-invvol`, `kalshi-weekly-fed-gdp-favourites-invvol` and
`kalshi-weekly-fed-gdp-favourites-invvol-730` hold these rules. All seven are rejected.

**What failed, and why.** 22 earlier draws chose these markets. Five were revisions of the
favourite rules. The write-ups give the same reasons:

- The favourite rules win often, but a few failed favourites cost whole stakes. In
  `kalshi-fed-far-favourites`, 10 of the 15 losses were bets against more hikes in 2022.
- The bands that the rules use leave out most fills. In the blackout, most favourites are
  above 97c, outside the band.
- The rules stake a few percent of the bankroll, so even a good return on each contract is
  a small part of the bankroll's return. The rest is the bill rate on idle cash.
- The maker variants assume fills at a trade price with no order book, and they did worse
  than the taker variants.

## 7. This quarter

### The quarter's news

From 1 October to 14 December 2026, our copy has trades on 75 days: 11,331 trades and
3,031,651 contracts in the `KXFED` markets. The quarter had two meetings in our data.

- **28 October 2026.** The markets settled to a hold at 4.00% at 18:17 UTC. The price of
  "above 4.00%" was 70c on 28 September, after the September hike. It fell to 13c a week
  before the meeting and 3c at the close. The market learned before the statement that a
  second hike was not likely.
- **9 December 2026.** The markets settled to a hike to 4.25% at 19:12 UTC, after the
  statement during the US session. The price of "above 4.00%" was 81c on 10 October and
  79c on 9 November. It was 98c on 2 December, a week before. So most of the hike was in
  the price by early December.
- **The busiest days.** By contracts, the busiest days were 20 November (282,182 contracts),
  10 November (243,074), 5 December (235,061), 7 December (219,507) and 9 December
  (175,867). They were in the month before the December decision. Our copy holds no news
  for these days, so this report can't say what moved them.
- **Sentiment.** Not applicable. `gdelt` has no series for this ticker
  (`scripts/ticker_news.py KALSHI-FED`).

### Ahead

- **Meetings.** The `KXFED` series gives the close times of the next three meetings. They
  are 27 January 2027 at 18:55 UTC, 17 March 2027 at 17:55 UTC and 28 April 2027 at 17:55
  UTC.
- **What the markets price.** The last trades of "above 4.25%" were 78c for January, 88c
  for March and 80c for April. The last trades of "above 4.50%" were 3c for January, 36c
  for March and 67c for April. These last trades are thin and some are days old. The
  January markets have only 86,442 contracts so far.
- **The ladder.** The 2027 meetings have 25 thresholds each, from 0.00% to 6.00%. Most of
  these thresholds will trade near 0c or 100c.

## 8. Ideas

These ideas come from a read of the full history to `data_through`. Each is a hypothesis
to test, not an edge.

- **Bet with a new hiking phase, not against it.** In 2022 the favourite rules lost when
  they bet against more hikes. The markets settled to hikes again in September and December
  2026. Rule: after a meeting settles to a hike, look at the next threshold up for the next
  two meetings. When it trades from 20c to 60c, buy yes as a taker and hold it to
  settlement. Source:
  the `kalshi-fed-far-favourites` write-up and
  `../literature/prediction-market-calibration.md`. Refuted if the return on the money
  staked after fees is at or below bills over the wait, or if 2022 alone gives the gain.
  `data_through: 2026-12-14`.
- **Thresholds in doubt only.** Most thresholds trade above 90c or below 10c, and the
  favourite rules mostly stake on those. Rule: trade only the threshold of each meeting
  whose last price is closest to 50c, and buy the side that the 3-month bill move favours.
  Source: section 4 here and `kalshi-fed-bill-lead`. Refuted by a mean excess over bills
  at or below 0, or by fewer than 40 settled positions. `data_through: 2026-12-14`.
- **A move after the decision.** After a statement, the next meeting's markets reprice. In
  October 2026, the next threshold's price fell from 70c to 3c over a month. Rule: look at the
  next meeting's nearest threshold in the 24 hours after a settlement. If it moves more
  than 10c, buy the side of the move and hold for five days. Source: section 7 here and
  `../literature/informed-trading-prediction-markets.md`. Refuted by a mean return after
  fees at or below 0 over the settled meetings. `data_through: 2026-12-14`.
- **Data first.** Add Kalshi's daily candles, with bid and ask closes, to the `kalshi`
  fetcher. The maker variants in section 6 can't be judged without quotes. Source:
  `registry/datasets/kalshi.yaml`. Refuted if the candles' spreads are so narrow that the
  maker results do not change. `data_through: 2026-12-14`.
