# Equity ETF rest-of-day intraday momentum

Draw `draw-1201220726`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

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
