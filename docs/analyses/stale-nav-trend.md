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
