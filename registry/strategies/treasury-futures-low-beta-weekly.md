# Ten-year Treasury futures against 30-year ones, at equal risk

Draw `draw-1223063414`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

## The claim

The 10-year Treasury note future (`ZN`) pays more for each unit of risk than the 30-year bond future (`ZB`). So a book that is long `ZN` and short enough `ZB` to carry the same risk earns a positive return over bills, after costs. The book has little exposure to the level of interest rates.

## The mechanism

Pension funds, insurers and other investors want more risk or more duration, but they can't borrow, or a rule limits their borrowing. So they buy the 30-year bond in place of a levered position in the 10-year note. That demand raises the price of the long bond and lowers its return for its risk. An investor who can use futures takes the other side: long the safer note, short the riskier bond. The investors who can't borrow pay for this. They accept a lower return for each unit of risk.

The book is also a bet on the slope between the 10-year and the 30-year yields. It gains when that slope rises, and it loses when the slope falls, such as when the Fed raises rates.

## The sources

- Frazzini, A. and Pedersen, L. H., "Betting Against Beta", NBER working paper 16601, December 2010, later in the *Journal of Financial Economics* 111(1), 2014. Its review is `docs/literature/betting-against-beta.md`. The working paper's sample ends in December 2009. Its Treasury factor, long short maturities and short long ones, had a Sharpe ratio of 0.85 from 1952 to 2009, before any cost. Most of that factor's long side is in maturities far shorter than 10 years. The project has no future on those. So the effect between 10 and 30 years should be smaller.
- Asness, C. S., Frazzini, A. and Pedersen, L. H. (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`. It gives the same mechanism between stocks and bonds.

Neither source tests `ZN` against `ZB`. That step is this thesis's own.

## What the dependency graph says

The research report on `ZB` (`docs/tickers/ZB.md`) finds no usable edge for `ZB` in the latest build. `ZN` has no report. The draw suggested edges into `6E`, `MGC` and `HE` only. So this rule rests on no edge, and no edge speaks for or against it.

## The exact rule

- Tickers: `ZN` and `ZB`, Yahoo's continuous front months, back-adjusted by ratio at each roll.
- Horizon: weekly.
- Score: minus the standard deviation of the last 252 daily returns. So the calmer contract ranks first. It is held long, and the other is held short, each at half of the book.
- Scale: each side is multiplied by the lower of the two volatilities over its own. So the calmer side stays at 50% of the book, and the riskier side shrinks until both carry the same risk. With `ZB` at 1.7 times the volatility of `ZN`, the book is 50% long `ZN` and about 29% short `ZB`.
- The rest is in three-month bills.
- The window is one year, as in the paper. It is set before the test and is not tuned.
- Benchmark: bills (`cash`), because the book is close to neutral to the level of rates.

## The result expected

A small positive return over bills, with a volatility near 2% a year and a Sharpe ratio between 0.1 and 0.3. The country-bond factor in the paper had 0.22 before costs.

## What would refute it

The thesis is refuted if the net Sharpe ratio is not above zero, or if the mean excess over bills after December 2009 is not above zero.
