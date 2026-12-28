# Buy the side of Kalshi's GDP markets that the lagged 10-year minus 3-month Treasury yield spread favours

Draw `draw-1228092514`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side that the contract replay cannot fill. The Polymarket Bitcoin series settle in a day or a month rather than a quarter. The ideas from `docs/tickers/KALSHI-FED.md` already have units. This unit therefore trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the 10-year minus 3-month US Treasury yield spread (FRED's `T10Y3M`), which no `KALSHI-GDP` unit reads yet. This thesis is committed before any code is written and before any backtest is run. No price of a GDP market was read first.

## The claim

Two quarters before the target quarter, the slope of the US Treasury yield curve (`T10Y3M`) carries information about real GDP growth that Kalshi's quarterly GDP markets underprice. Buying `no` on mid-priced `KALSHI-GDP` threshold contracts when the lagged quarterly mean spread is inverted (at or below 0 percentage points), and buying `yes` when the lagged quarterly mean spread is steep (at or above 1.5 percentage points), earns positive excess return over three-month US Treasury bills after Kalshi's taker fees.

## The mechanism

- **The yield curve leads real output.** Estrella and Hardouvelis (1991) show that the spread between the 10-year US Treasury yield and the 3-month US Treasury bill yield predicts real US GNP growth two to four quarters ahead. A steep curve reflects accommodative monetary policy and expected expansion. An inverted curve reflects tight monetary policy and expected slowdown or recession.
- **Lagged macro structure is slow to enter thin contract books.** Kalshi's quarterly GDP contracts trade thinly up to 90 days before release. Traders focus on near-term headlines and contemporaneous releases rather than a yield-curve signal formed two quarters earlier.
- **How this differs from existing `KALSHI-GDP` units.** `kalshi-gdp-two-year-yield` reads the contemporaneous quarterly change in `DGS2`. `kalshi-gdp-credit-spread` reads the 28-day change in high-yield spreads. `kalshi-gdp-lending-standards` reads the quarterly bank lending survey. None reads the classic Treasury term spread (`T10Y3M`) at a two-quarter lead.
- **Who loses:** traders who price quarterly GDP thresholds from recent momentum or headline narratives without discounting the lagged monetary-policy transmission captured by the yield curve.

**Why it may fail.** The 2022 to 2024 US Treasury curve stayed inverted for nearly two years while US real GDP growth stayed positive. If that cycle broke the post-war yield-curve link, or if Kalshi's prices already reflected consensus slowdown expectations, inverted-curve `no` bets will lose. Thin trading also limits fills in early quarters.

**What is known before the test.** I know the broad path of US rates and GDP from 2021 to 2026: `T10Y3M` was steep in 2021 and early 2022, inverted from late 2022 through late 2024, and turned positive again afterward, while US GDP grew in most quarters of 2023 and 2024. Most existing `KALSHI-GDP` units are rejected. No parameter is set from those outcomes.

This is a new signal on `KALSHI-GDP`, not a revision of an existing unit, so it names no `family`.

## The sources

- **Main source:** Arturo Estrella and Gikas A. Hardouvelis (1991), "The Term Structure as a Predictor of Real Economic Activity", *Journal of Finance*, 46(2), June 1991, pp. 555–576. Sample period: 1955 to 1988 (`sample_end: 1988-12-31`, `published: 1991-06-01`). Their study tests quarterly US real GNP growth regressions on the 10-year minus 3-month Treasury spread and does not test binary prediction markets. The 90-day window, 0.0 and 1.5 percentage-point thresholds, 15c to 85c price band, and 3% stake are this unit's own fixed choices.

## What the dependency graph says

`KALSHI-GDP` has no edges in `registry/graphs/all.json`, and there is no report `docs/tickers/KALSHI-GDP.md`. This thesis uses no graph edge, and none agrees or disagrees with it.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-GDP` contract with a numeric threshold in its id:

- **Window:** the contract closes within `days_to_close: 90` days and has at least one prior trade.
- **Signal:** read FRED's `T10Y3M` as known at the decision (`params["signals"]`). Identify the contract's target quarter `q` from its close date (`quarter_of(c.closes)`). Take the calendar quarter `lag_quarters: 2` quarters before `q`, and compute the arithmetic mean of all `T10Y3M` observations dated in that lagged quarter. If no observation falls in that quarter, place no order.
- **Side:** buy `no` when the lagged quarterly mean spread is at or below `invert: 0.0` percentage points. Buy `yes` when the lagged quarterly mean spread is at or above `steep: 1.5` percentage points. Otherwise place no order.
- **Price band:** buy the chosen side only when its last traded price is between `low: 0.15` and `high: 0.85` inclusive.
- **Size:** `stake: 0.03` of the bankroll per contract, filled as a taker paying Kalshi's fee, and held to settlement. The replay buys each contract at most once.
- **Benchmark:** cash (three-month US Treasury bills).

All parameters are fixed before testing and are not searched. The 90-day window, 15c to 85c price band, and 3% stake match the other `KALSHI-GDP` signal strategies.

## The result expected, and what refutes it

- **Expected:** positive mean excess return over Treasury bills after Kalshi's fees, positive Sharpe ratio, and a `candidate` or `paper trade` verdict with gains across multiple quarters rather than a single quarter.
- **Refuted by:** mean excess return at or below zero after fees, or a `rejected` verdict. Because contracts in one quarter share a single GDP release, the sample spans roughly 20 independent quarters, so statistical power is limited.
