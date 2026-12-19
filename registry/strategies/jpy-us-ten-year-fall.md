# The yen against the dollar with the last quarter's move in the US ten-year yield

## The claim

At the start of each month, hold JPYUSD (the Japanese yen, bought with US dollars) long when the US ten-year Treasury yield is lower than 63 daily values before, and short when it is higher. From the start of the data to now, this earns a higher Sharpe ratio than JPYUSD bought and held, after spreads, commissions and carry.

## The mechanism

The yen is the usual funding currency. Japan's long rates were held near zero for most of the sample, and from 2016 to 2024 the Bank of Japan pinned its ten-year yield. So the gap between US and Japanese long yields moves mostly with the US yield. A wider gap pays more to Japanese life insurers and pension funds that hold Treasuries unhedged, and to carry traders who borrow yen. When the US yield rises, money flows out of the yen. When it falls, those investors hedge or bring money home, and the yen gains. US long yields move in long cycles with the Federal Reserve's policy path, and the market does not price the whole cycle at its first step. So a quarter in which the yield fell tends to be followed by a month in which the yen keeps gaining, and a quarter in which it rose by a month in which the yen keeps losing. The holders of yen who stay long through a rise of US yields, and the carry traders who stay short through a fall, lose to the rule.

## The sources

- The carry review ([carry](../../docs/literature/carry.md), Koijen, Moskowitz, Pedersen and Vrugt) gives the channel: a currency's expected return moves with its rate gap. This rule uses the change in the long-rate gap, not its level, and reads it from the US yield alone. No source states this rule. The step from the channel to the rule is this thesis's own, so the spec sets no `source` and the thesis gives no sample end or publication date.
- `fx-dollar-yield-slope` (rejected) timed three dollar pairs, the yen among them, with the level of the US ten-year less three-month spread. `cad-rate-gap-change` and `fx-carry-change` (both rejected) timed pairs with the change in the short-rate gap. This unit reads the change in the long yield on the yen alone, so it is a new family, not a revision of any of them.
- No ticker report covers JPYUSD. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The draw suggested two edges into JPYUSD from the build as of 2020-01-01: from Altria's stock (MO) at a lag of two days with a positive sign, and from FRED's DEXJPUS at a lag of five days with a negative sign. DEXJPUS is the same price quoted the other way, so that edge says the pair reverts over a few days. Neither fits a monthly rule. The build's usable edges into JPYUSD (`registry/graphs/suggested-edges.json`) hold none from a US yield. So the thesis uses none of the graph's edges, and it neither agrees nor disagrees with them.

## The exact rule

- Ticker: JPYUSD. A held pair earns the Japanese three-month rate less the US one each day (the ticker's `rates`), and a short pays it. Benchmark: JPYUSD bought and held (the default).
- Rebalance: monthly, on daily bars.
- Score: `difference(lag(series(fred.DGS10), quarter), series(fred.DGS10))`, with `quarter: 63`: the ten-year yield 63 of its daily values before, less the yield now, each read as it was public then. It is above zero when the yield fell.
- Sizing: the whole book on the side of the score's sign (`side: sign`): long JPYUSD when the yield fell, short when it rose.
- No parameter was tuned. 63 daily values is a quarter, the span that `cad-rate-gap-change` and `fx-carry-change` used.

## The result expected, and what refutes it

Expected: a Sharpe ratio above JPYUSD's, because the rule is short the yen in 2005 to 2006, 2013, 2021 to 2022 and 2024, when US yields rose and the yen fell, and long in 2007 to 2008 and 2010 to 2012, when they fell and the yen gained. A short also earns the carry, which is positive for most of the sample. The rule may lose when the yen moves on its own news, such as the end of the Bank of Japan's yield control in 2024, and in the quarters when yields turn.

Refuted if the net Sharpe ratio is not above JPYUSD's, or if it is not above zero.
