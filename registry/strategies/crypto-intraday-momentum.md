# Intraday momentum in bitcoin and ether, on the UTC day

Draw `draw-1202043408`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** The first hour of the UTC day predicts the sign of the last hour in bitcoin and ether, so trading it earns a positive net return.
- **Rule:** In the last UTC hour, 23:00 to 24:00, hold each of BTC-USD and ETH-USD long or short in the direction of its 00:00 to 01:00 return, else bills.
- **Result:** Sharpe -16.28 against the benchmark's +0.94 from 2015 to 2026, with a drawdown of 100% against 91%; rejected.

## The claim

The first hour of the trading day predicts the sign of the last hour, in bitcoin and ether as in SPY. So trade each of BTC-USD and ETH-USD in the last hour of the UTC day, 23:00 to 24:00, in the direction of its return over the first hour, 00:00 to 01:00. The book earns a positive return after costs.

## The mechanism

Shen, Urquhart and Wang find that bitcoin's intraday momentum comes from liquidity provision, not late-informed trading: traders who take the other side of the early move are paid back near the day's end, as positions are closed or hedged then. The ones who lose to the rule are those who supply liquidity late in the day against the day's direction.

## The sources

- Shen, D., Urquhart, A. and Wang, P. (2022). Bitcoin intraday time series momentum. *The Financial Review* 57(2), 319–344. The accepted manuscript is at <https://centaur.reading.ac.uk/100181>. Only its abstract and summaries were read: the first half-hour's return positively predicts the last half-hour's, driven by liquidity provision, with gains largest in falling markets. Because bitcoin trades all day, the authors define the trading day by volume. The summaries don't say which hours that gives.
- Gao, Han, Li and Zhou (2018), reviewed in `docs/literature/market-intraday-momentum.md`, for the same pattern in SPY, which `spy-intraday-momentum` tests.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Yahoo's hourly bars.
- Horizon: hourly.
- Day: the UTC calendar day. **This is this thesis's choice, not the paper's**, which defines the day by volume. Yahoo's hourly bars are whole hours, so the paper's half-hours become the first and last hour.
- Score: each ticker's return over the bar from 00:00 to 01:00 UTC, read at the 22:00 bar: `return(lag(price, first), one)`, with `first: 22` and `one: 1`.
- Signal: act only on the bar that starts at 22:00 UTC (`clock(UTC) >= $entry_start and clock(UTC) < $entry_end`, 22 and 23), so the position is held from 23:00 to 24:00. Long if the score is above zero, short if below (`side: sign`), in equal shares. Bills otherwise.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: a small positive mean return in the held hour before costs, and a positive return after costs if the spreads are near their quoted levels.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. BTC-USD and ETH-USD have no quoted spread in the registry, so their spreads come from the range estimator, which overstates them (#1175). The rule trades twice a day, so costs may decide it.

## The result

The test: `scripts/backtest.py crypto-intraday-momentum`, on Yahoo's hourly bars from 2024-12-03 to 2026-12-02 (17,467 periods), with idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95.

| Metric | Strategy, net | 1/N of the two, held long |
| --- | --- | --- |
| Total | −70.6% | −45.6% |
| A year | −45.9% | −26.3% |
| Volatility | 8.5% | 51.6% |
| Sharpe ratio | −7.17 | −0.33 |
| Max drawdown | −71.5% | −61.4% |

The book was in the market 4.3% of the time, one hour a day. Costs came to 77.2% of capital.

**The thesis did not hold, even before costs.** The harness reports that the rule's return before costs isn't positive. So in these two years, the sign of the first UTC hour didn't predict the last for BTC-USD or ETH-USD, though the coins fell sharply, the kind of market in which the paper finds the gains largest.

**The costs are overstated, but don't decide it.** The coins have no quoted spread in the registry, so theirs come from the range estimator (#1175), and #1189 found the harness charges every fill on the stock venue. The sign before costs is what refutes the thesis.

## What it did without

- **The paper's trading day.** It defines the day by volume. This test used the UTC day, which may not be the paper's.
- **Half-hour bars.** Yahoo's hourly bars turn the paper's first and last half-hours into hours.
- **A long sample.** Yahoo keeps about two years of hourly bars.
- **A quoted spread and a crypto cost model.** See #1175 and #1189.

## Literature issues opened

- Issue #1210: Shen, Urquhart & Wang (2022), *The Financial Review*.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The signal is now the same day's. With the gate at 22:00 UTC the rule fills at 00:00 UTC and holds 00:00 to 01:00 UTC, not 23:00 to 00:00.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio -7.17, net total -70.6%, before costs +6.5% (net total plus costs), DSR 0.00 |
| At the close (now) | `rejected`, net Sharpe ratio -7.01, net total -74.5%, before costs -0.4% (net total plus costs), DSR 0.00 |

Both runs used the same store and the same day's data, 2024-12-03 to 2026-12-02. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 22:00 UTC now enters at 23:00 and holds to 24:00, as this write-up says. But the rule reads the bars closed by 22:00, so `lag(price, 22)` reads 23:00 to 24:00 UTC of the day before, not 00:00 to 01:00 of the same day. #1260 revises the lag as a new trial.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -7.01, net total -74.5%, before costs -0.4%, DSR 0.00 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -7.80, net total -73.0%, before costs +4.3%, DSR 0.00 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.
