# Three hourly gold futures rules that hold at different hours, under hierarchical risk parity

Draw `draw-1223113116`: an explore draw for an hourly portfolio in commodities. I wrote this thesis before any test.

The draw suggested `commodities-unless-unemployment-jumps` and `time-series-momentum-long-capped-trend`, with `hrp` weighting. Neither suggested strategy acts hourly. Following `futures-hourly-clock-hrp`, this portfolio keeps the suggested `hrp` weighting and holds three hourly commodity futures rules on the same CME Globex hourly calendar. Each member comes from a distinct family and trades COMEX gold futures (`MGC` or `GC`):

- `precious-metals-overnight-mgc` (`MGC`), from `precious-metals-overnight`.
- `metals-pre-fomc-gold` (`GC`), from `metals-macro-announcement`.
- `gold-follows-euro-shock-hourly` (`MGC`, reading `6E`), alone in its family.

None of the three sits in an existing portfolio. The harness rejects all three alone on Yahoo's 730-day hourly history, but each earned a positive net Sharpe ratio over cash. Selecting positive-Sharpe members from multi-trial families introduces selection bias on the 2024 to 2026 sample that a single portfolio trial does not count.

## The claim

Combining three hourly COMEX gold futures rules that hold in different hours under hierarchical risk parity beats the best member alone. Specifically, it earns a higher net Sharpe ratio over cash than the best individual sleeve.

## The mechanism

Each rule holds gold futures for a distinct part of the clock and holds three-month Treasury bills (`DTB3`) otherwise:

- `precious-metals-overnight-mgc` holds `MGC` long from 16:00 to 07:00 New York time and bills during the US day.
- `metals-pre-fomc-gold` holds `GC` long from 24 hours before each scheduled FOMC statement to 2 hours before it. That window spans one night and one US day roughly eight times a year.
- `gold-follows-euro-shock-hourly` holds `MGC` long or short for one hour after a move in CME Euro FX futures (`6E`) above 2 standard deviations over the last 120 bars.

The three rules rarely fire together during US daytime hours. When `precious-metals-overnight-mgc` sits in bills during the US day, `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly` can still fire.

The portfolio harness computes each sleeve's return spread from its current holdings over the trailing window (`portfolios.weights`). A sleeve that holds only bills gets spread 0 and weight 0. As `commodities-hourly-minvar` and `futures-hourly-clock-hrp` showed, a windowed weighting therefore acts as a clock. When only one sleeve holds futures, HRP puts the full book into that sleeve. When two or three sleeves hold at once, HRP splits capital between them in inverse proportion to cluster variance. Overlapping orders on `MGC` between `precious-metals-overnight-mgc` and `gold-follows-euro-shock-hourly` net before IBKR costs.

Who loses: the counterparties of each sleeve's edge, if it exists. Overnight liquidity providers in gold, sellers of gold before scheduled FOMC statements, and slow quotes in `MGC` after a sharp `6E` move each come from separate flows. The portfolio adds no edge of its own. It keeps the book invested across more active hours while keeping idle hours in bills.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests use simulated Gaussian returns, so it states no sample end. The journal published it in 2016, before the data starts. The spec has no `source`.
- Blose, Gondhalekar and Kort (2018), cited by `precious-metals-overnight-mgc` for the overnight return in gold. It appeared in 2018, and the spec states no sample end.
- Lucca and Moench (2015), reviewed in `docs/literature/pre-fomc-drift.md` and cited by `metals-pre-fomc-gold` (sample end `2011-03-31`, published 2015).
- Lo and MacKinlay (1990), cited by `gold-follows-euro-shock-hourly` for lead-lag across markets (sample end `1987-12-31`, published 1990).
- `futures-hourly-clock-hrp`, for the clock behaviour of hourly HRP over 460 CME bars.
- The three members' own backtests on Yahoo's hourly bars from July 2024 to December 2026 (all rejected alone):
  - `precious-metals-overnight-mgc`: net Sharpe ratio +1.29, total return +77.7%, max drawdown −12.6%.
  - `metals-pre-fomc-gold`: net Sharpe ratio +0.49, total return +15.1%, max drawdown −3.7%.
  - `gold-follows-euro-shock-hourly`: net Sharpe ratio +0.40, total return +16.2%, max drawdown −5.9%.

## What the dependency graph says

Neither `MGC` nor `GC` has a ticker report in `docs/tickers/` yet. In `registry/graphs/suggested-edges.json` (`all-2020-01-01`, built on daily and monthly series through 2020-01-01), five incoming Granger edges point to `GC=F` or `MGC=F`:

- `yahoo-finance/GLD` to `yahoo-finance/GC=F` at lag 5 days, sign +1.
- `yahoo-finance/SLV` to `yahoo-finance/GC=F` at lag 1 day, sign +1.
- `fred/CP0000EZ19M086NEST` (Euro-area HICP) to `yahoo-finance/GC=F` at lag 2 months, sign −1.
- `fred/DGS5` and `fred/DGS3` (US Treasury yields) to `yahoo-finance/MGC=F` at lag 3 days, sign −1.

This portfolio uses none of those daily or monthly edges. Its sleeves act at hourly horizons on the session clock, the FOMC calendar, and one-hour `6E` shocks. The negative daily edges from US Treasury yields (`DGS3`, `DGS5`) to `MGC=F` align with gold's macro rate sensitivity behind `metals-pre-fomc-gold`. Even so, that sleeve acts on the scheduled announcement clock rather than lagged yield changes.

## The exact rule

- Strategies: `precious-metals-overnight-mgc`, `metals-pre-fomc-gold` and `gold-follows-euro-shock-hourly`, each run with its own spec and parameters.
- Weighting: `hrp`, with `window: 460` (about 20 trading days of 23-hour CME Globex sessions). HRP reads each sleeve's book returns over the last 460 hourly bars from its current holdings, using past closes only.
- A sleeve that holds only bills gets weight 0. When no sleeve holds futures, weights are equal and the book holds bills.
- Rebalance: at each hourly bar in the portfolio harness. Overlapping orders on `MGC` net before costs.
- Costs: Interactive Brokers' futures fees and spreads (quoted 1 bp on `MGC`, range-estimated on `GC`), with idle cash earning `DTB3`.
- Benchmark: the portfolio harness's default, 1/N buy and hold of the members' tickers (`GC` and `MGC`).

## The result expected, and what refutes it

Expected: a positive net Sharpe ratio over cash, near or modestly above `precious-metals-overnight-mgc`'s +1.29. The daytime FOMC and euro-shock sleeves can add return when the overnight sleeve sits in bills. Even so, the harness will likely reject the portfolio. The 2024 to 2026 sample is a strong gold bull market where 1/N buy and hold of `GC` and `MGC` sets a high bar. Yahoo's 730-day hourly history also gives too few FOMC cycles and no bear market for high DSR or StepM power.

Refuted if the portfolio's net Sharpe ratio over cash is at or below the best member's on the same bars. It also fails if its excess return over the 1/N benchmark after costs is at or below 0.
