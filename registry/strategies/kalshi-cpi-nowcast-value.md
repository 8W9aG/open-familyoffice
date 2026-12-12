# Buy the side of Kalshi's CPI markets that the Cleveland Fed's nowcast says is too cheap

Draw `draw-1212150450`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/polymarket_prices.py`). The two Polymarket Bitcoin series name no strike in their contracts, so a rule can't compare their prices with a model of Bitcoin. This unit uses the draw's last suggestion, `KALSHI-CPI`, whose market ids hold their thresholds. This thesis was committed before any code was written or any test was run. Only the specs and the summaries of the other CPI units were read first: `kalshi-cpi-nowcast-gap`, `kalshi-cpi-nowcast-momentum` and `kalshi-cpi-gasoline-momentum`, all of which follow a week's move, and `kalshi-gdp-nowcast` and `kalshi-payrolls-base-rate`, which are value rules on other releases.

## The claim

The Cleveland Fed's inflation nowcast is free and out each business day. Kalshi's CPI prices don't take it in fully. So on each day of a market's last 30 days, the side whose chance under the nowcast is well above its last price is cheap, and buying it earns more than its cost after Kalshi's fee.

## The mechanism

- **Why it should earn money.** Each Kalshi CPI market asks whether the month-on-month change of the seasonally adjusted CPI, as the BLS first publishes it to one decimal, is above a threshold. Most of the change that is known before the release comes from gasoline and oil prices, and the nowcast of Knotek and Zaman (2014) reads exactly those, daily. A bettor who trades on a feeling for inflation, or on last month's number, sets prices that the nowcast can correct.
- **Who loses.** The takers and makers who hold the side that the nowcast disfavours: retail bettors on the "inflation is hot" or "inflation is cooling" story of the day.
- **Why it might fail.** Professional traders on Kalshi read the same nowcast, and economists' consensus adds what the nowcast misses (core goods, shelter, seasonal factors). Then a gap from the nowcast is the nowcast's own error, not a mispricing. The write-up of `kalshi-cpi-nowcast-gap` already gives evidence of this: the sides it bought had a mean nowcast chance of 81.2% and won 72.0%. Those were sides chosen after a week's move, not this rule's sides, but they show that an error of 0.14 points may be too narrow. This rule keeps that error, measured before any Kalshi CPI market, and doesn't fit a wider one to the result.

## Sources

- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. headline and core inflation", Federal Reserve Bank of Cleveland working paper 14-03. Published 2014. Its sample end is not stated here, so none is given. Every Kalshi CPI market is after its publication, so the whole test is after the source. Literature issue #1991 covers it.
- Knotek and Zaman (2023) on the nowcast's real-time record: literature issue #2296.
- The nowcast's error of 0.14 points is the root mean square error over the CPI releases for August 2013 to May 2021, as `kalshi-cpi-nowcast-gap` measured it. All of them are before the first Kalshi CPI market of the test.

## What the dependency graph says

There is no research report for `KALSHI-CPI` in `docs/tickers/`, and the graph's suggested edges hold no edge into a Kalshi series. The rule uses no graph edge.

## The rule

- Universe: Kalshi's CPI markets (`KXCPI` and the older `CPI` ids), each one threshold of one month's change. The reference month and the threshold come from the market's id.
- Each day, for each open market that closes within `days_to_close` = 30 days, and whose last trade is at most `fresh` = 1 day old:
  - read the newest Cleveland Fed nowcast of the market's month that was known then;
  - its chance of yes is Φ((nowcast − threshold − 0.05) / `error`), with `error` = 0.14, because the published change is rounded to 0.1;
  - buy the side whose chance is `gap` = 10c or more above its last traded price, when that price is from `low` = 15c to `high` = 85c.
- Each order spends `stake` = 3% of the bankroll, as a taker who pays Kalshi's fee. The replay fills it at later taker trades and buys each market at most once. It holds each contract to its payout.
- Benchmark: cash.

## Result expected, and what refutes it

- **Expected:** the sides bought win more often than their mean cost with the fee. The return on each dollar staked is above 0, and the bankroll earns more than bills, with a Sharpe above 0.5.
- **Refuted:** the sides bought win no more often than their cost (a return on each dollar staked at or below 0), or the harness rejects the unit. A win rate well below the mean nowcast chance would also say that the 0.14-point error is too narrow for decisions up to 30 days before the release.
