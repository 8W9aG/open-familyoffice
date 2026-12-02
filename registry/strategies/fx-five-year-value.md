# Currency value: hold the currency that has fallen most over five years

Draw `draw-1202034516`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

A currency that has fallen a long way over five years tends to recover over the next quarters, and one that has risen a long way tends to give some back. So at the start of each quarter, hold EURUSD and USDJPY each long if its base currency fell against its quote over the last five years, and short if it rose. The book earns a positive return after costs and carry.

## The mechanism

Over years, exchange rates revert toward purchasing power parity: a currency that buys too little abroad draws exports and capital, which lift it, and the reverse. Asness, Moskowitz and Pedersen find a value premium in currencies that correlates with value in other asset classes, so part of it may be pay for a shared risk. The ones who lose are those who chase a currency's long trend past its fair value.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Their currency value is the five-year spot change less the change in relative CPI, "the 5-year change in purchasing power parity", on 10 currencies from 1979. Their Table I gives it a Sharpe ratio of 0.44, gross of costs.

## The exact rule

- Tickers: EURUSD and USDJPY, the only tradable FX pairs in the registry. Each earns its two currencies' short-rate gap as carry (#1081).
- Horizon: quarterly.
- Score: `difference(value(zero), return(price, window))`, minus the five-year return, with `window: 1260` daily bars and `zero: 0`. Long when it is above zero and short when below (`side: sign`), in equal shares, gross 1.
- Benchmark: the default, 1/N of the two held long.

This uses the nominal change, not AMP's real one. Each ticker's score reads only its own price and shared series, so it can't subtract its own pair's two CPIs (#1188). How much the inflation gaps would change the signal wasn't measured. Japan's inflation has run below the US's for most of the sample, so the nominal change overstates how much the yen gained in real terms.

## The result expected, and what refutes it

Expected: a small positive return after costs, with a Sharpe ratio below the paper's 0.44, since two pairs are far fewer than ten.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
