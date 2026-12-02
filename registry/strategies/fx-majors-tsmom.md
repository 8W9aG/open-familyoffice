# Time-series momentum across seven major currency pairs

Draw `draw-1202104519`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test.

## The claim

A currency pair that has risen over the past year tends to keep rising. So each week, hold each of seven major pairs long if its 12-month return is positive and short if negative, in equal shares, earning or paying each pair's interest-rate gap. The book earns a positive return after costs and carry, with little exposure to the dollar as a whole.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in currency forwards as in other assets: under-reaction to news, then over-reaction late in a trend, as investors chase it. Central banks move rates in long cycles, so a currency's trend partly reflects a slow change in its rate gap, which the market prices only gradually. The ones who lose are those who bet on a quick reversal of a long move. Because the rule is applied pair by pair, it works whatever way a pair is quoted: long USDCHF bets on the dollar, long EURUSD on the euro.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, which tests time-series momentum in currencies among other assets.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/currency-momentum.md`: cross-sectional currency momentum earns up to 10% a year before costs, but its gain is concentrated in minor currencies, and the 12-month version earns 1.40% a year after the full quoted spread, with a t-statistic of 0.74. These seven are all majors, so a small result is likely.

## The exact rule

- Tickers: EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, each with its quoted spread and its two short rates (#1081, #1198).
- Horizon: weekly.
- Score: `return(price, window)`, the return over the last `window: 252` daily bars. Long when positive, short when negative (`side: sign`), in equal shares, gross 1.
- Benchmark: the default, 1/N of the seven held long.

## The result expected, and what refutes it

Expected: a small positive return after costs and carry, with a Sharpe ratio around 0.2 to 0.4.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
