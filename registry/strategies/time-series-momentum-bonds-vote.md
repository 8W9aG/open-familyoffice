# Long-only bond ETF trend on a vote of 1-, 3- and 12-month excess returns

Draw `draw-1213124606`: a revise draw for `time-series-momentum-long-nofut` in bonds (monthly). This revision keeps `time-series-momentum-long-nofut` and the other members of the `time-series-momentum` family published unchanged. This thesis is committed before any test.

## What failed in `time-series-momentum-long-nofut`

`time-series-momentum-long-nofut` holds each of nine ETFs and FX pairs long when its 252-bar price return is above zero, and bills otherwise. It is rejected under decision rule version 6 (#1562): its deflated Sharpe ratio on the excess over bills is below 0.95.

Its bonds-only revision, `time-series-momentum-bonds-long-excess`, fixed its bond legs' signal (total return less bills, not price) and tested the long-or-bills rule in TLT, IEF, AGG and HYG. It is rejected too (Sharpe +0.28, DSR 0.200). Its write-up names the failure that matters most:

1. **The 12-month signal was too slow for 2022.** HYG and AGG still had a 12-month total return above bills in early 2022, so the book held them into the bear market and made −0.6% against bills' +2.0%. The long-or-short member, `time-series-momentum-bonds`, made +16.2% that year. A bond bear market that starts fast is half over before a 12-month return turns negative.
2. **After 2022, the book barely earned its slot.** With bills at 4–5%, a fund must beat a high bill rate to be held. A 12-month window keeps a fund in for months after its trend over bills has stopped.

Neither member tested a faster signal in bonds. `time-series-momentum-futures-vote` tested the long-only vote of 1-, 3- and 12-month returns, but in eight futures of all classes, on price, not on total return less bills.

## The claim

In US bond ETFs, a vote of the 1-, 3- and 12-month total returns in excess of bills times a long-or-bills book better than the 12-month excess return alone. A book that holds each of TLT, IEF, AGG and HYG in a fixed quarter slot when at least two of its three excess returns are above zero, and bills otherwise, earns more than bills after costs and UK tax. It steps out of a fast bond bear market, such as 2022, sooner than `time-series-momentum-bonds-long-excess`.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find time-series momentum in each of their 13 bond futures, and Hurst, Ooi and Pedersen (2017) find trends in 15 bond markets back to 1880. Their explanation is under-reaction at first and over-reaction later. A cycle of rate rises lasts years, and the market prices each step only as it comes. The 1- and 3-month returns turn first when a cycle starts: in a vote, they need only agree with each other to take a fund out, so the book leaves within one to three months, not after most of a year. The 12-month return keeps the book in through a short fall inside a long rally, because a single fast signal can't take the fund out alone.

Huang, Li, Wang and Zhou (2020) find that the profit of time-series momentum is on the long side, where assets also earn their risk premia. The long-or-bills form keeps the term and credit premia while the trend is up, and pays no short-side loss in rallies.

Those who lose to the rule are holders who must keep duration through a bear market, such as funds with a fixed benchmark, and investors who buy bonds for their yield and hold them while rates rise.

## The sources

- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29. Reviewed in `docs/literature/century-of-trend-following.md`. It is the main source: the equal mix of 1-, 3- and 12-month excess returns. Its sample ends in 2016, and it was published in 2017.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Its signal is the excess return over the financing rate.
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794. Reviewed in `docs/literature/time-series-momentum-is-it-there.md`.
- `time-series-momentum-bonds-long-excess.md` and `time-series-momentum-futures-vote.md`, for what failed and what was tested.

## What the dependency graph says

TLT, IEF, AGG and HYG have no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into any of them. The thesis uses no graph edge.

## The exact rule

- Tickers: TLT, IEF, AGG and HYG, from Yahoo Finance, as in `time-series-momentum-bonds-long-excess`.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `fast: 21`, `medium: 63`, `slow: 252`, `per_fast: 1200`, `per_medium: 400`, `percent: 100`, `zero: 0`, `max_weight: 0.25`.
- Excess return over a window of `n` bars: the fund's total return over the last `n` bars, with dividends reinvested, less the mean of FRED's three-month bill rate (`DTB3`) over its last `n` values, divided by 100 × 252 / `n`. So the 21-bar return subtracts the mean rate over 1,200, the 63-bar return over 400, and the 252-bar return over 100. This scales the annual bill rate to each window, about a month, a quarter and a year.
- Condition: a fund is held when at least two of its three excess returns (21, 63 and 252 bars) are above `zero`.
- Score: the 252-bar excess return. With fixed equal slots it only orders the funds and doesn't change the weights.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight`, as in `time-series-momentum-futures-vote`. Each fund has a fixed slot of a quarter of the book; an empty slot earns bills.
- Benchmark: `cash` (`DTB3`), as in `time-series-momentum-long-nofut`.

## The result expected, and what refutes it

Expected: a positive mean excess over cash after costs and UK tax, a better 2022 than `time-series-momentum-bonds-long-excess`'s −0.6%, costs under a third of the gross Sharpe ratio, and a net Sharpe ratio above that member's +0.28. The fast legs trade more often, so costs will be higher than its 4% of the Sharpe ratio. The family has 25 trials, and bonds' excess over bills is small, so a deflated Sharpe ratio of 0.95 is unlikely. The expected verdict is `rejected` on that check.

Refuted if the mean excess over cash after costs and tax is at or below zero, if the net Sharpe ratio is at or below `time-series-momentum-bonds-long-excess`'s +0.28, or if the 2022 return is no better than its −0.6%. If the excess is positive only before Hurst, Ooi and Pedersen's sample end (2016) and not after it, the edge didn't hold out of sample.
