# G10 currency carry, value and momentum, at minimum variance

Draw `draw-1202152524`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

## The claim

Carry, value and momentum in currencies earn their returns at different times. Value and momentum are negatively correlated, and carry loses in crashes when momentum often gains. So a portfolio of the registry's three cross-sectional G10 currency strategies, one for each style, weighted by shrunk minimum variance, has a higher net Sharpe ratio than its best sleeve, with a smaller drawdown.

The draw asked for a daily portfolio. The registry's daily FX strategies are calm-market filters on one pair (`aud-calm-filter`, `yen-calm-filter`, `yen-calm-filter-smoothed`), not styles, so none is a sleeve here. A portfolio's horizon is its finest sleeve's, so this one is monthly.

## The mechanism

Momentum buys currencies that have risen; value buys those that have fallen over five years, so the two take opposite sides much of the time. Carry is long high-rate currencies, which fall together in crashes, while momentum turns short a currency after it starts to fall. Each style alone carries its own risk, and much of that risk cancels in the mix. The ones who lose are the investors who hold one style alone through its bad years.

## The sources

- Asness, Moskowitz and Pedersen (2013), "Value and momentum everywhere", Journal of Finance 68(3): value and momentum are negatively correlated within and across asset classes, currencies among them.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md` and `docs/literature/currency-momentum.md`: carry loses when global FX volatility rises; currency momentum earns returns of its own.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), reviewed in `docs/literature/carry.md`.
- Ledoit and Wolf (2004) for the shrunk covariance, as in `commodities-hourly-minvar`.

## The exact rule

- Sleeves, each a cross-sectional strategy on the same seven dollar pairs (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY):
  - `g10-fx-carry`: quarterly, the two highest-carry pairs long and the two lowest short. Candidate.
  - `fx-g10-value-band`: quarterly, five-year reversal with a ±10% band. Rejected alone.
  - `g10-fx-momentum-3m`: monthly, the sign of each pair's three-month return. Rejected alone.
- Weighting: `shrunk_min_variance`, over a trailing window of 252 daily returns, with orders netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with a drawdown smaller than carry's -30.5%, and small or negative correlations between the sleeves.

Refuted if the net Sharpe ratio is at or below the best sleeve's, or the deflated Sharpe ratio is below the harness's level.
