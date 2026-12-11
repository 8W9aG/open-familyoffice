# Currency value as a dollar-neutral sort: the cheapest two G10 currencies against the dearest two

Draw `draw-1211035304`: a revise draw for a quarterly strategy in the fx market, on `fx-five-year-value`. This unit is a new trial in the family `fx-five-year-value`, whose seven members are all rejected. This thesis was written before any test.

## The claim

Across seven G10 currencies, each quoted in US dollars, the two whose dollar price fell most over five years beat the two whose price rose most over the next quarter. So at the start of each quarter, hold the two cheapest long and the two dearest short. This dollar-neutral book earns more than bills after costs and carry.

## What failed before, and what this changes

Every earlier member makes a time-series bet on each pair: long or short on the sign of the pair's own five-year change, with or without a band, a carry filter, a momentum filter or CPI deflation (`fx-five-year-value`, `fx-g10-value-band`, `fx-g10-value-carry-agree`, and the four EURUSD members). Such a book holds a net dollar position most of the time. When the dollar rose for years, as it did from 2011 to 2022, the book stayed short the dollar against currencies that kept falling. So the dollar's trend, not relative value, set most of the result.

Asness, Moskowitz and Pedersen's currency value is a cross-sectional factor. It ranks currencies against each other, and holds the cheap ones long and the dear ones short with zero net weight. This unit uses that form. Each currency is quoted in dollars (EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD, CHFUSD), so a rank compares currencies, and two long legs and two short legs of equal weight cancel the dollar. The related `fx-g10-value-momentum` (not in this family) ranked pairs in mixed quotes, with USDJPY, USDCAD and USDCHF beside EURUSD, so its rank compared the dollar against some currencies and the currencies against the dollar. It also mixed in momentum. A pure value sort in one quote has not been tried.

## The mechanism

Over years, real exchange rates revert toward purchasing power parity. A currency that buys too little abroad draws exports and capital, which lift it, and the reverse. A sort keeps that relative pull and removes the dollar's own trend, which no relative-value force sets. AMP find that currency value correlates with value in other classes and loads negatively on funding liquidity, so part of its return may be pay for a shared risk that appears in a liquidity crisis. The ones who lose are those who chase a currency's long trend past its fair value, and hedgers who must hold a currency whatever its price.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Their currency value is the five-year change in purchasing power parity on 10 currencies from 1979. Their Table I gives the currency value factor a Sharpe ratio of 0.44, gross of costs. The sample ends in July 2011 (sample end 2011-07-31), and the paper was published in 2013, as the review gives them.

## What the dependency graph says

None of the seven tickers has a research report in `docs/tickers/`, and the graph's edges are not in this checkout. The rule uses no edge from the graph.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD, each the price of one currency in dollars. Each earns or pays its two currencies' short-rate gap as carry (#1081, #1415).
- Horizon: quarterly.
- Score: `difference(value(zero), return(price, window))`, minus the five-year spot return, with `window: 1260` daily bars and `zero: 0`. The cheapest currency has the highest score.
- Sizing: `weights: equal`, `side: long_short`, `top: holdings` with `holdings: 2`. The two highest scores are held long and the two lowest short, at equal weights.
- Benchmark: cash, three-month bills.

It uses the nominal change, not AMP's real one, because a rule can't read a CPI bound to each ticker. Low-inflation currencies (the yen and the franc) look dearer in nominal terms than in real terms, so the book leans short of them. Those are also the low-rate currencies, so the nominal sort leans toward carry. The write-up reports the carry earned.

## The result expected, and what refutes it

Expected: a small positive excess return over bills after costs, with a Sharpe ratio well below the paper's 0.44: seven currencies are fewer than ten, the change is nominal, and the span after 2011 is out of sample.

Refuted if the mean return after costs is at or below the bill rate, or the deflated Sharpe ratio is below the harness's level.
