# Currency carry per unit of volatility, quarterly

Draw `draw-1204100901`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

A pair's carry divided by its volatility predicts its next quarter's return better than its carry alone. At the start of each quarter, rank the seven dollar pairs with known rates (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY) by their carry over their volatility of daily returns in the last 63 bars. Hold the two pairs with the highest ratio long and the two with the lowest short. The net Sharpe ratio is above 0, above the benchmark's, and above `g10-fx-carry`'s, which ranks the same pairs on the carry level only.

## The mechanism

Carry is the return that a pair earns if its spot rate does not move. The pair's volatility is the size of the spot moves that can take that return away. So carry over volatility is the pair's Sharpe ratio if the spot rate has no drift, and a rank on it prefers a rate gap that is cheap to hold. A pair with a large rate gap and a large volatility, such as a commodity currency before a crash, has a high carry rank but a lower ratio rank. Those who lose to the rule are the investors who sort on the rate gap alone and hold the volatile high yielders. They are the ones whom a volatility shock forces to sell (Menkhoff, Sarno, Schmeling and Schrimpf 2012, `docs/literature/carry-fx-volatility.md`).

## The sources

- Denis, Descombes and de La Guéronnière, "Carry trades and volatility risk", Banque de France, Eco Notepad post No. 433, published 2026-02-11. The note defines the carry-vol ratio as "3-month yield differential for each currency pair, divided by its implied 3-month volatility". It says that comparing carry-vol ratios can find better trades than rate differentials alone. Its G10 strategy holds three high yielders long and three low yielders short. It states no rebalancing rule and no sample end. So the spec gives only its publication date, and almost all of the backtest is before that date.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" (`docs/literature/carry.md`): the level of carry predicts currency returns. `g10-fx-carry` tests it on these pairs.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility" (`docs/literature/carry-fx-volatility.md`): carry loses when FX volatility rises.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates (#1081) and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Score: `ratio(carry, volatility(price, quarter))` with `quarter: 63`. Carry is the base currency's OECD 3-month interbank rate less the quote currency's, as known at the bar. Volatility is the standard deviation of the pair's daily returns over the last 63 bars, about three months.
- Sizing: `side: long_short`, `top: 2`, equal weights. The note's G10 strategy holds three long and three short of ten currencies. With seven pairs, three and three would leave only one pair out, so the rule keeps `g10-fx-carry`'s two and two, which makes the two directly comparable.
- Benchmark: the default buy-and-hold.
- Source: the note, published 2026-02-11, with no sample end.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0, above the benchmark's and above `g10-fx-carry`'s, with a smaller worst drawdown than `g10-fx-carry`'s. The ratio and the carry level choose the same pairs most of the time, so the two strategies' returns will have a high correlation.

Refuted if the net Sharpe ratio is at or below 0, at or below the benchmark's, or the deflated Sharpe ratio is below the harness's level. If it passes those but its Sharpe ratio is not above `g10-fx-carry`'s, the volatility adds nothing to carry here.
