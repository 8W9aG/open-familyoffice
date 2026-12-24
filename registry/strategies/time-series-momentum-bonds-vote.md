# Long-only bond ETF trend on a vote of 1-, 3- and 12-month excess returns

Draw `draw-1213124606`: a revise draw for `time-series-momentum-long-nofut` in bonds (monthly). This revision keeps `time-series-momentum-long-nofut` and the other members of the `time-series-momentum` family published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** A vote of 1-, 3- and 12-month excess returns times bond ETFs better than the 12-month excess return alone.
- **Rule:** Each month, hold each of TLT, IEF, AGG and HYG in a quarter slot if two of its three excess returns over bills are positive, else bills.
- **Result:** Sharpe +0.28 and +3.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 10%; rejected.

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

## The result

The test: `scripts/backtest.py time-series-momentum-bonds-vote`, on Yahoo's prices from 2003-08-04 to 2026-12-11 (5,878 periods), rebalanced monthly. Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay IBKR's US stock costs, and the result is before UK tax. The rule could start only when TLT and IEF had 252 bars; AGG and HYG join when they have theirs.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.175 against the level 0.95, over the family's 26 trials. StepM doesn't reject a zero alpha. The mean excess over cash after costs and tax is +0.000003 a period, so that check passed, but only just. The pool-candidate check failed: the in-market PSR is 0.916 against 0.95, and the exposure null's p-value is 0.225.

| Metric | This revision, net | Cash (`DTB3`) | `time-series-momentum-bonds-long-excess` |
| --- | --- | --- | --- |
| Total | +98.3% | +52.0% | +89.0% |
| A year | +3.0% | +1.8% | +2.8% |
| Volatility | 4.4% | | 3.6% |
| Sharpe ratio | +0.28 | | +0.27 |
| Max drawdown | −10.0% | 0.0% | −9.3% |

The other member's figures are from its record after this family rerun. Mean gross exposure was 57%, and the book held at least one fund in 84% of periods. Costs took 6% of the Sharpe ratio before costs, against 4% for the 12-month member, well within Carver's third. The book's mean excess over AGG, its competitor, is −0.000008 a period.

**Returns by year, against the 12-month member and bills.**

| Year | This revision | `time-series-momentum-bonds-long-excess` | Bills |
| --- | --- | --- | --- |
| 2008 | +10.3% | +11.0% | +1.5% |
| 2011 | +13.7% | +7.7% | +0.1% |
| 2013 | −3.7% | −0.3% | +0.1% |
| 2016 | +6.5% | +1.3% | +0.3% |
| 2020 | +6.2% | +2.4% | +0.4% |
| 2021 | −0.7% | −2.3% | +0.0% |
| 2022 | −2.4% | −0.6% | +2.0% |
| 2023 | −2.4% | +4.9% | +5.2% |
| 2024 | +0.5% | +2.4% | +5.2% |
| 2025 | +3.0% | +4.2% | +4.2% |
| 2026 | +0.0% | +1.4% | +3.7% |

The vote earned more in the rallies of 2011, 2016 and 2020, and lost less in 2021. But it did worse in the two years that the revision was made for. In 2022 it lost 2.4%, against the 12-month member's 0.6%. In 2023 it lost 2.4% while bills earned 5.2%. The fast legs exit early, but they also re-enter on each short bond rally, such as those of late 2022 and late 2023, and then sell after the next fall. A choppy bear market whipsaws a fast vote more than a slow signal.

**The thesis was refuted.** The mean excess over cash after costs and tax is positive, and the net Sharpe ratio, +0.28, is just above the 12-month member's +0.27. But the 2022 return, −2.4%, is worse than that member's −0.6%, which the thesis named as a refutation. The expected verdict, `rejected` on the deflated Sharpe ratio, came true.

**After the source (Hurst, Ooi and Pedersen's sample end, 2016-12-31).** The mean excess over cash is +0.000117 a period before the date (3,378 periods, Sharpe +0.90) and −0.000043 after it (2,500 periods, Sharpe +0.36). The edge didn't hold after the source: since 2017 the book has earned less than bills.

## What it did without

- **A long bond sample.** The funds start in 2002, so the sample has one bond bear market, 2022. Total-return indices from FRED would reach back past 1981; they are recorded under `wanted` in `time-series-momentum-bonds-long-excess.yaml`, and this unit needs them as much.
- **A bill return for each window.** The signal subtracts the mean bill rate over each window, scaled by 252 bars a year. That is a proxy for the bills that the window earned.
- **Hurst, Ooi and Pedersen's sizing.** The paper averages the three signals' positions and targets volatility, long or short. This unit is long-only, with a fixed quarter slot and a vote, as in `time-series-momentum-futures-vote`.
- **Independent bets.** Three of the four funds are bets on Treasury duration, so the four slots often flip together.

## The family

The family's 25 other trials were rerun with this one (`--family`), so each record counts 26 trials. No member's verdict changed: each was rejected already.

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/century-of-trend-following.md`, `docs/literature/time-series-momentum.md`, `docs/literature/time-series-momentum-is-it-there.md`).
