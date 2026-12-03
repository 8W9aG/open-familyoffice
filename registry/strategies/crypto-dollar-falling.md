# BTC and ETH in quarters after the broad dollar falls

Draw `draw-1203072012`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the Federal Reserve's nominal broad US dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values (about one quarter of business days), as known then. Hold three-month Treasury bills otherwise. The claim is that crypto earns more in the quarter after a falling dollar than in the quarter after a rising dollar, by enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry gates crypto on the dollar. `gold-dollar-trend` and `ief-macro-momentum` read the dollar for gold and bonds.

## The mechanism

A strong dollar tightens global financing conditions. Non-US borrowers owe dollars, so a rising dollar weakens their balance sheets, and banks lend and take risk less (Avdjiev, Du, Koch and Shin, 2019). The dollar is then a barometer of risk appetite across markets. Crypto has no cash flows and is held mainly by leveraged, risk-seeking buyers, so it should be among the first assets that they sell when dollar funding tightens, and among the first that they buy when it eases.

The losers are buyers who hold crypto through a dollar squeeze. The gain to the rule comes from the bills that it holds in those quarters, if crypto falls then.

The dollar trends at quarterly horizons (time-series momentum in currencies, Moskowitz, Ooi and Pedersen, 2012), so the last quarter's move says something about the next quarter's conditions.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The mechanism: the dollar as a gauge of global bank leverage and risk-taking. It tests no crypto rule, so the spec gets no `source` and the backtest no split by it.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. The persistence of currency trends.
- Practitioners' posts (Cointelegraph, KuCoin's blog) report a negative correlation between the dollar index and bitcoin in some spans, and say themselves that it isn't a rule to trade. They aren't evidence here.
- The 63-value window is fixed before the test to match one quarter, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then (ALFRED vintages, with FRED's estimated first releases before them).
- Horizon: `quarterly`.
- Parameters: `window: 63`, `zero: 0`.
- Score: `price` (every coin with a price is held when the gate is open).
- When: `return(series(fred.DTWEXBGS), window) < $zero`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: the gate is open in about half of the quarters. The mean quarterly return of `1/N` in open quarters is above that in closed quarters. The rule's net Sharpe ratio is above `1/N`'s, and its maximum drawdown is smaller.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if `1/N`'s mean return in quarters after a falling dollar is no higher than in quarters after a rising dollar.
