# Equity ETF rest-of-day intraday momentum

Draw `draw-1201220726`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** The day's move to 15:30 predicts the last half-hour, so trading it beats bills after costs.
- **Rule:** At 15:30 New York time, hold VNQ, SMH and SPYD long or short by the sign of the return since the last close, until 16:00, else bills.
- **Result:** Sharpe -17.40 and -99.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

Each trading day at 15:30 New York time, buy each of `VNQ`, `SMH` and `SPYD` whose return from the previous trading day's 16:00 close to today's 15:30 close (six hourly bars) is above zero, and sell it short if that return is below zero. Hold those positions for the last half-hour bar of the day, 15:30 to 16:00, in equal shares of the book. Hold cash (three-month Treasury bills) on every other bar. This rule earns a positive net return above cash after trading costs, driven by end-of-day hedging demand in the same direction as the day's move.

## The mechanism

Baltussen, Da, Lammers and Martens (2021) find across more than 60 futures markets that the return over the "rest of the day" (from the previous close to 30 minutes before the close) predicts the return in the final 30 minutes with the same sign. They trace the effect to mechanical end-of-day hedging demand from market participants with short gamma exposure: options market makers rehedging delta before the close, and daily-reset leveraged and inverse ETFs rebalancing to maintain their stated leverage multiples.

Both groups must buy after an intraday rise and sell after an intraday drop regardless of price impact, creating temporary price pressure into the 16:00 close. In equities, semiconductor ETFs (`SMH`, alongside 3x leveraged funds `SOXL` and `SOXS`) and real estate ETFs (`VNQ`, alongside leveraged funds `DRN` and `DRV`) face direct sector hedging and rebalancing flows, while `SPYD` holds S&P 500 dividend stocks exposed to broad index closing flows. Those who lose to the rule are leveraged-ETF holders paying daily rebalancing impact, short-gamma option sellers demanding immediacy near the close, and closing-auction counterparties who absorb the order imbalance.

This strategy differs from `spy-intraday-momentum`, which follows Gao, Han, Li and Zhou (2018) on `SPY` alone using only the first bar's return (prior close to 10:30). Here the signal covers the full rest of the day up to 15:30, capturing afternoon moves that also drive end-of-day hedging, and tests three equity ETFs that no strategy in the registry trades yet.

## The sources

- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. <https://doi.org/10.1016/j.jfineco.2021.04.029> (SSRN 3760365). Only its citation, RePEc record and published summary findings were read here, not the full paper's tables or equity-ETF cost breakdown. A literature issue will be opened for a full review.
- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414 (`docs/literature/market-intraday-momentum.md`). Already reviewed in this repo. It shows intraday momentum in SPY and ten other ETFs, and notes that Yahoo's 730-day hourly window gives low statistical power.

## The exact rule

- Tickers: `VNQ` (Vanguard Real Estate ETF), `SMH` (VanEck Semiconductor ETF) and `SPYD` (SPDR Portfolio S&P 500 High Dividend ETF), from Yahoo Finance.
- Horizon: `hourly`.
- Parameters: `rod_bars: 6`, `entry_start: 14.5`, `entry_end: 15`.
- Signal (`score`): `return(price, rod_bars)`. On a normal seven-bar US equity session (09:30 to 16:00), at the close of the `14:30` bar (15:30 New York time), six bars back is the previous trading day's `15:30` bar close (16:00). On an early-close day or a day with a missing bar, six bars back shifts by the missing bars.
- Condition (`when`): `clock(America/New_York) >= $entry_start and clock(America/New_York) < $entry_end`. The rule enters only on the `14:30` bar close (15:30) to hold across the `15:30` to `16:00` closing bar, and stays in bills otherwise.
- Sizing: `weights: equal`, `side: sign` (gross exposure 1, split equally across the three ETFs, each long when its rest-of-day return is above zero and short when below).
- Benchmark: `cash` (FRED three-month Treasury bill rate, `DTB3`), because the strategy is long-short and sits in bills for six of seven bars each day.

## The result expected, and what refutes it

Expected: a positive net excess return over `cash`, a positive gross signal per trade (hit rate above 50%), and a net Sharpe ratio above 0.5 over Yahoo Finance's roughly two-year hourly sample. Because two years contain about 500 trading days, statistical power is low.

Refuted if the mean excess return over `cash` after costs is at or below zero, if the deflated Sharpe ratio is below the harness's 0.95 level, or if daily round-trip costs across three ETFs take more than Carver's one-third limit of the gross Sharpe ratio and erase the signal.

## The result

The test: `scripts/backtest.py etf-rod-intraday-momentum`, on Yahoo Finance hourly bars from 2024-01-04 to 2026-12-01 (5,072 periods, 721 traded days). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR US stock costs. The tax check runs before tax because the UK tax model here does not cover short positions.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `cash` after costs is −0.000161 a period (and −0.000237 against competitor `SPY`).

| Metric | Strategy, net | Cash (3-month bills) |
| --- | --- | --- |
| Total | −50.0% | +13.4% |
| A year | −21.2% | +4.4% |
| Volatility | 3.4% | 0.3% |
| Sharpe ratio | −6.92 | +16.41 |
| Max drawdown | −50.1% | 0.0% |

Mean gross exposure was 11.0%, and turnover was 22.1% a rebalance (one full round trip each trading day). Costs, summed over the run as a share of capital, were 66.7%. Because the return before costs is already negative, costs take all of the Sharpe ratio.

**The signal before costs.** Across the 721 traded closing bars, the equal-weight basket averaged −0.53 bps a trade (t = −0.68, standard deviation 21.22 bps). Its hit rate was 50.62% (t = +0.34), for a cumulative gross sum of −3.86%. Breaking the signal down by ticker shows why:

| Ticker | Trades | Mean gross (bps) | t-stat | Hit rate | Hit t-stat |
| --- | --- | --- | --- | --- | --- |
| Basket | 721 | −0.53 | −0.68 | 50.62% | +0.34 |
| VNQ | 720 | +0.73 | +0.79 | 50.83% | +0.45 |
| SMH | 720 | −3.07 | −1.73 | 47.08% | −1.57 |
| SPYD | 719 | +0.77 | +1.06 | 51.04% | +0.56 |

**The thesis did not hold.** Both the gross signal and the net result refute it. `VNQ` and `SPYD` showed tiny, insignificant continuation (+0.73 and +0.77 bps a trade), far too small to pay daily spreads. `SMH` — the ETF with the largest leveraged-fund and options market of the three — reversed into the close (−3.07 bps a trade, hit rate 47.08%). Even at zero cost, the rule lost money over 2024–2026. Daily round-trip trading compounded that loss to −50.0% net.

## What it did without

- **The full paper.** We read only the citation, RePEc record and summary findings of Baltussen et al. (2021) before testing. #1070 asks for a full review, including whether positive dealer gamma regimes invert the signal into reversal.
- **Quoted spreads.** None of `VNQ`, `SMH` or `SPYD` has a quoted bid/ask spread in `registry/tickers/`. The harness estimated spreads from hourly high-low ranges (`spreads.py`, #255), which likely overstates live ETF spreads. Because the gross signal is negative, lower spreads would not save the rule.
- **A long intraday record.** Yahoo Finance keeps about 730 calendar days of hourly bars (721 trading days here), giving low statistical power on one recent regime.
- **Dealer gamma sign and closing auctions.** The rule trades every day without conditioning on dealer gamma exposure or volatility. It also pays continuous-market spread estimates at both entry and exit rather than a zero-spread market-on-close auction.

## Literature issues opened

- #1070: Baltussen, Da, Lammers & Martens (2021), *Journal of Financial Economics*.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The rest-of-day signal is now the same day's. With the gate at 14:30 the rule fills at 16:00 and holds to the next day's 10:30 close, not the last half-hour.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio -5.53, net total -41.8%, before costs +17.8% (net total plus costs), DSR 0.00 |
| At the close (now) | `rejected`, net Sharpe ratio -2.38, net total -61.2%, before costs +7.0% (net total plus costs), DSR 0.00 |

Both runs used the same store and the same day's data, 2024-01-04 to 2026-12-01. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 14:30 now enters at 15:30 and holds to 16:00, as this write-up says. But the rule reads the bars closed by 14:30, so `return(price, 6)` runs from the day before's 15:30 close to today's 14:30 close, not from the previous close to 15:30. The return to 15:30 isn't known when the order is placed. #1260 revises the window as a new trial.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -2.38, net total -61.2%, before costs +7.0%, DSR 0.00 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -8.30, net total -58.0%, before costs +8.5%, DSR 0.00 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -99.14% | -99.01% |
| Sharpe ratio, net | -17.380 | -17.402 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 87.4% | 87.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
