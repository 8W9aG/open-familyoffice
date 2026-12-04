# Overnight session hold in COMEX micro gold futures (MGC), with a quoted spread

Draw `draw-1204134626`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`). This unit is trial 4 of `family: precious-metals-overnight`. The three earlier members stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **Trial 1, `precious-metals-overnight`** (`GLD` and `SLV`): rejected. `SLV` cost too much, and the ETF's "night" held the US open.
- **Trial 2, `precious-metals-overnight-gld`** (`GLD` only): rejected. It still held the US open, and its DSR was too low.
- **Trial 3, `precious-metals-overnight-gc`** (`GC`, 17:00 to 08:00 ET): rejected on costs only. Before costs, the held night bars made +0.79 bps a bar (`t` +2.58), and the US-day bars lost −0.29 bps a bar. So the mechanism held. But costs took 105% of the Sharpe ratio before costs, about 12 bps a round trip. That cost is the harness's CHL estimate from hourly ranges, which is mostly volatility (#1175, #1659). `GC` has no quoted spread in `registry/tickers/`. A real COMEX gold spread is near one tick.

So trial 3 tested the cost model more than the strategy. This trial addresses that, and only that.

## Why a new ticker, and not a spread on `GC`

A `spread` on `registry/tickers/GC.yaml` would change the costs, and so the records, of the 25 other strategies and 2 portfolios that hold `GC`. That change belongs to #1659, which asks for quoted spreads on futures as a whole. This trial uses COMEX micro gold futures (`MGC`, 10 troy ounces) as a new ticker with its own quoted spread. No other unit holds `MGC`, so no other record changes.

`MGC` is also the contract that a family office can size. One `GC` contract is 100 ounces, about USD 370,000 at today's price. One `MGC` contract is about USD 37,000. The harness fills fractional contracts, so this matters for the live trade, not for the test.

## The claim

Gold earns its return outside US trading hours. Held only from the 17:00 ET close to the 08:00 ET close each day, COMEX micro gold futures beat bills after a realistic spread, IBKR's fees and UK tax.

## The mechanism

As in trial 3: Blose, Gondhalekar and Kort (2018) find that the return of gold comes overnight, not in the US day. The proposed causes are physical demand in Asia, the London price auctions, and a premium for holding risk while US markets are shut. US-hours hedgers and traders who hold gold only in US hours are the losers. `MGC` tracks the same COMEX gold price as `GC`, so it has the same night return.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy was found, so this thesis gives no sample end and no publication day, only the year of the issue. Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns (`docs/literature/overnight-intraday-tug-of-war.md`): daily round trips are sensitive to costs.
- CME Group's E-micro gold contract specifications, for the contract size and the tick (<https://www.cmegroup.com/markets/metals/precious/e-micro-gold.contractSpecs.html>, read on 2026-12-04).
- `precious-metals-overnight`, `precious-metals-overnight-gld` and `precious-metals-overnight-gc` (this registry): trials 1 to 3 of the family.

## The exact rule

- Family: `precious-metals-overnight` (trial 4).
- Ticker: `MGC` (Yahoo's continuous front month `MGC=F`), registered in this PR with a quoted spread of 1 bp. The tick is USD 0.10 an ounce. Gold was above USD 2,400 for the whole sample, so 1 bp is at least 0.24 dollars, more than two ticks. No page that could be read states a typical spread, so 1 bp is a bound of two ticks or more, not a measured spread.
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`, the same as trial 3. They were not fitted.
- Condition (`when`): `clock(America/New_York) >= $open_hour or clock(America/New_York) < $exit_hour`. It acts at the 16:00 bar, so it buys at the 17:00 close. It sells at the 08:00 close.
- Sizing: `weights: equal`, `side: long`. Out of the window, the capital earns bills.

## The result expected, and what refutes it

Expected: costs fall from about 12 bps to under 2 bps a round trip. The night return before costs is as in trial 3. So the net return is more than bills, and costs take less than a third of the Sharpe ratio before costs.

Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if DSR over the family's 4 trials is less than 0.95. Refuted as a revision if its net Sharpe ratio is not more than trial 2's (+0.59 on the refreshed record).

A risk known before the test: 2.4 years of hourly bars, all in a gold bull market, give a DSR test little power over 4 trials. A pass on costs with a fail on DSR would say that the strategy needs a longer sample (`databento-cme`), not that it fails.
