# IEF when the real yield is high

Draw `draw-1203061428`: an explore draw for a quarterly strategy in the bonds market. The draw suggested AGG, HYG, IEF and TLT, with Yahoo Finance prices. This thesis was written before any test.

## The claim

At the start of each quarter, hold IEF (the 7–10 year Treasury fund) if the 10-year TIPS yield (FRED's `DFII10`) is above its mean over the last 1,260 daily values, which is about five years. Hold bills otherwise. A real yield that is high against its own recent past marks a cheap bond. So the rule earns more per unit of risk than holding IEF, and it is out of IEF in the years when the real yield is low and bonds are dear.

## The mechanism

A bond's real yield is what its holder earns over inflation. When it is high against its past, the term premium that the holder is paid is probably also high, and a high term premium forecasts higher bond returns over the next quarters. Asness, Moskowitz and Pedersen (2013) find this across ten countries' government bonds: the bonds with the highest real yield (the 10-year yield less a 5-year inflation forecast) beat those with the lowest by 2.0% a year, with a Sharpe ratio of 0.73. That is the most reliable of their bond value measures. Their main measure, the 5-year change in the 10-year yield, gives a Sharpe ratio of only 0.18.

This thesis makes two changes that the paper does not make. The paper ranks countries against each other at each date. This rule compares one country's real yield with its own last five years, so it times one bond in place of ranking several. The paper's real yield uses analysts' inflation forecasts from Consensus Economics. This rule uses the TIPS yield, the real yield that the market prices, which is public each day.

The traders who lose to the rule are the buyers who hold duration when real yields are low, such as investors who must match liabilities whatever the price, and who then take the losses when real yields go back up.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *The Journal of Finance* 68(3), 929–985, June 2013. Read in the authors' copy, <https://pages.stern.nyu.edu/~lpederse/papers/ValMomEverywhere.pdf>, by text extraction. The paper says: "All series are monthly and end in July 2011." Its government bond sample is January 1982 to July 2011, and Table I's fixed income panel is 01/1983 to 07/2011. Sample end: 2011-07-31 (the paper gives only the month). Published: the June 2013 issue. The `source` field gives the year, 2013, because the paper states no day.

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: quarterly.
- Signal: `series(fred.DFII10) > mean(series(fred.DFII10), window)`, with `window: 1260` daily values of the series.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- The window of five years follows the paper's 5-year look-back for value. It was not tuned. This is the family's only trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's own, with a smaller drawdown, from 2008 (the first quarter with five years of `DFII10`) to now. The rule should be out of IEF for much of the low real yields of 2012–2021, and in IEF after real yields rose in 2022–2023.

Refuted: if the Sharpe ratio is not above IEF bought and held, or if the excess over IEF after the paper's sample end is not above 0. A `rejected` verdict from the harness also refutes it.
