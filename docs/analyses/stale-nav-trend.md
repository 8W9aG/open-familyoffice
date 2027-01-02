# Does a short trend in stale-priced bond funds earn a Sharpe ratio of 2? (2026-12-27)

A bond mutual fund sets one price a day, its net asset value (NAV). Many of its bonds didn't trade that day, so their marks lag. News then reaches the NAV over days or weeks, and the NAV trends. An investor deals at the NAV itself, so the trend can be earned. The holders who stay in the fund pay for it. The registry has tested one such fund, `VWEHX`, and only with slow signals. This page was committed before any fund below was pulled.

## The rules, fixed before the test

- **Funds (15), one or more for each kind of bond that seldom trades:** high yield `VWEHX`, `FAGIX`, `PRHYX`; loans `FFRHX`; emerging markets `PREMX`, `FNMIX`; municipal `VWAHX`, `VWLTX`, `VWITX`, `PRFHX`; corporate `VWESX`, `VFICX`, `VFSTX`; mortgages `VFIIX`; many sectors `RPSIX`. The list isn't changed after the pull, except for a fund with no data.
- **Signal:** hold a fund when its total return over the last 20 trading days is above that of bills. Else hold bills.
- **Timing:** the signal reads the NAV of day t. The order deals at the NAV of day t+1, so the return starts on day t+2.
- **Buying back:** after a sale, no purchase of the same fund for 30 calendar days. Large fund houses have such rules against frequent trading.
- **Dividends:** these funds accrue income daily and pay it monthly. So each payment is spread over the days since the payment before it. The signal uses the last known payment's rate. A payment over 2.5 times the median of the last 12 counts on its own day, as a capital gain.

| Trial | Weights |
| --- | --- |
| N1 | Each fund with data has an equal slot of the capital |
| N2 | Each fund's slot is in proportion to 1 over its volatility in the last 252 days. The slots sum to 1 |
| Control | N1's rule on exchange-traded funds of the same bonds: `HYG`, `JNK`, `BKLN`, `EMB`, `MUB`, `HYD`, `LQD`, `VCSH`, `MBB`. They trade all day, so their prices aren't stale |

## What would refute it

- The goal fails when the Sharpe ratio of daily returns over bills is under 2.0, over the whole sample or from 2016.
- Daily returns of a stale price have a volatility that is too low. So the Sharpe ratio of monthly returns is the fair figure, and the goal must hold on it too.
- The mechanism fails when the control does as well as the funds.
- **Stress, fixed now:** a fee of 1% on each sale of a high-yield, loan or emerging-market fund, as some of them charged in the past.

## The portfolio test, fixed after the result above and before its own run

One portfolio, P1, in a daily model outside the harness. It has the live portfolio's eight members at their recorded sizes, with three changes:

- Football is the live rule on all 22 divisions, at 2% volatility a year.
- N2 joins. It overlaps with `vwehx-lending-standards`, so each of the two has two-thirds of a share of the risk, as the live portfolio's rule for overlap says. N2's size is at most 1.
- The members share a budget of 1. When they ask for more, each is scaled down pro rata.

## Result

Run on 2026-12-27, to 4 December 2026. All figures are over bills, from models outside the harness. The first run stopped on an indexing error before it printed a result, so the run below is the first with figures.

| | Daily, whole sample | Monthly, whole sample | Daily, from 2016 | Monthly, from 2016 | Daily, from July 2021 |
| --- | --- | --- | --- | --- | --- |
| N1, equal slots, from 1986 | +2.12 | +1.33 | +0.98 | +0.64 | +0.25 |
| N2, inverse volatility, from 1986 | +2.34 | +1.36 | +1.15 | +0.69 | +0.45 |
| N2 with the 1% fee | +1.19 | +0.67 | -0.21 | -0.12 | -0.89 |
| Control on ETFs, equal slots, from 2002 | +0.64 | +0.49 | +0.13 | +0.11 | -0.41 |
| Control on ETFs, inverse volatility, from 2003 | +0.41 | +0.33 | +0.08 | +0.06 | -0.39 |

- **The goal fails by this page's own test.** The daily Sharpe ratio is above 2.0 over the whole sample. The monthly one isn't, and neither is one from 2016.
- **The mechanism holds.** The rule on traded funds of the same bonds earns little.
- **Its best years are old.** N2 earned 2.9% a year over bills, with a volatility of 1.3% and a drawdown of 3.2%.

**The portfolio, P1.** The same daily model gives the live eight +1.60, where the record gives +1.59.

| Sizes | Portfolio | Daily, whole sample | Monthly, whole sample | Daily, from 2016 | Daily, from July 2021 |
| --- | --- | --- | --- | --- | --- |
| From the whole record | The live eight | +1.60 | +1.41 | +1.65 | +1.12 |
| From the whole record | P1 | +2.12 | +1.70 | +1.86 | +1.30 |
| From the past only | The live eight | +1.35 | +1.21 | +1.33 | +0.94 |
| From the past only | P1 | +1.88 | +1.50 | +1.55 | +1.11 |

The sizes from the past are set each January, after a year of returns, and start in 1992. This check was added after P1's result. The registry ranks a portfolio by its past-only figure, so P1 counts as +1.88.

**What weakens it:**

- The funds are ones that still exist in 2026.
- The members of the live eight were chosen with their records known.
- The model estimates how much capital each member holds. The harness must confirm the figures.
- Each fund house's rules on buying back, minimums and fees need a check before a paper trade.
