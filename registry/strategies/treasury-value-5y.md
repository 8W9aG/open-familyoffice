# Treasury futures when yields are higher than five years ago

Draw `draw-1202124044`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## The claim

Bonds are cheap when their yield has risen a long way, and cheap assets earn more. So at the start of each quarter, hold 10-year and 30-year Treasury note and bond futures (ZN and ZB) in equal shares while the 10-year Treasury yield is higher than it was five years earlier, and bills otherwise. The book earns more per unit of risk than holding the two throughout.

## The mechanism

Yields mean-revert over long horizons: a long rise in yields overshoots as investors extrapolate inflation and rate hikes, then partly reverses, and the bonds bought after the rise gain. Asness, Moskowitz and Pedersen find a value premium in every asset class they study, correlated across them, and read it as pay for a common risk. The ones who lose are the sellers of bonds after a long rise in yields.

## The sources

- Asness, Moskowitz and Pedersen (2013), reviewed in `docs/literature/value-momentum-everywhere.md`. Their bond value measure is the five-year change in the 10-year yield. It is their weakest result: a Sharpe ratio of 0.07 for bond value, against 0.70 with the real yield and 1.10 with a composite, measures the review notes were chosen after the first one failed. This test uses the measure the paper states first.

## The exact rule

- Tickers: ZN and ZB, Yahoo's continuous front-month futures.
- Horizon: quarterly.
- Signal: hold while `difference(series(fred.DGS10), lag(series(fred.DGS10), window)) > $zero`, the 10-year yield's change over its last `window: 1260` daily values (about five years), with `zero: 0`.
- Sizing: equal shares of the two, long only, else bills. This is the time-series form of the signal, so it doesn't go short, unlike the paper's long-short across ten markets.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: little. The paper's own bond value Sharpe ratio is 0.07, so the rule may match buy-and-hold or trail it.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level. Yahoo's continuous futures carry roll jumps (#464).
