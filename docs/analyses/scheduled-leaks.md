# Can a small account collect the value that some funds leak? (2027-01-01)

Two products can hold the same asset while one loses value on a known schedule. The loss comes from fees, from the cost of leverage, or from the roll of futures. A trade that buys the asset and sells the leaking fund short collects it, and needs no forecast of a price. `ibit-bito-roll-spread` on `main` is one case. Its record was too good, because its short didn't pay the whole of each payout (#5170).

This page fixes five trades before any return. We saw only the first and last day of each series.

## Rules for all trades

- **Hedge:** one dollar of the fund sold short, against its asset bought in the amount of the fund's sensitivity. That is the slope of the fund's daily returns on the asset's, over the last 60 sessions.
- **Decision:** at each close. The trade is at the next close. A pair trades to open, and again when the hedge is more than 10% from its target.
- **Start:** each pair starts after 60 sessions of the fund.
- **Size:** all shorts together are 50% of the capital, in equal parts for the pairs that are open. The purchases are at most 150% of the capital, and all sizes fall together to keep to that.
- **Payouts:** a short pays each payout in full.
- **Interest:** the cash from a short earns nothing, which is the published term of a large broker for an account under USD 100,000. Our own cash earns the bill rate. A purchase above our cash pays the bill rate and 1.5%.
- **Trade costs:** 2 basis points for an asset and 5 for a fund, of each dollar traded.
- **Borrow fee:** an assumption for each trade, because we have no history of true fees. Each result also gives the fee at which the gain is zero.

## The five trades

| Trade | Sells short | Buys | Borrow fee a year |
| --- | --- | --- | --- |
| LK1 | 18 funds with up to twice the daily return of one share | the share | 5% |
| LK2 | 13 funds with two or three times the daily return of a sector or an index | the plain fund | 3% |
| LK3 | both the bull and the bear fund of 10 indexes, in equal dollars | nothing | 3% |
| LK4 | 13 funds that sell options on one share and pay out the income | the share | 5% |
| LK5 | the nearest-month fund of oil, and of gas | the 12-month fund of the same | 3% |

- LK3 has no hedge. It trades when one side is more than 25% away from the other.
- A sixth pair, the old crypto trusts against the cheap ones, has too little history for a test. We report its gap only.
- The trade of index futures against shares needs the prices of single contracts, so it waits.

## A pass

- a monthly Sharpe ratio over bills of +0.6 or more from 2018, or from the first month if that is later.
- a t-statistic of 2.5 or more over all months, because there are five trades.
- a gain that stays above 0 at twice the assumed borrow fee.

A pass is a candidate. It needs true borrow fees before it counts.

## Limits known before the test

- We chose funds that trade today or that we knew by name. A fund that closed is missing, and funds close after large falls. A short of those would gain, so this limit makes the result look worse, not better.
- LK1 and LK4 have at most five years.
- A broker can recall the shares, and its fee can rise on the day when the trade needs them.

## Results

We ran each trade once, on 1 January 2027. All five fail. Each ratio is a monthly Sharpe ratio over bills, after all costs at the assumed borrow fee.

| Trade | First month | All months | t | To 2017 | From 2018 | From 2023 | Gain a year |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LK1, funds on one share | 2022-11 | -0.27 | -0.6 | none | -0.27 | -0.28 | -0.4% |
| LK2, funds on an index | 2006-09 | -0.46 | -2.1 | -0.51 | -0.44 | -2.77 | -0.9% |
| LK3, bull and bear pairs | 2009-02 | +0.37 | 1.6 | +0.89 | +0.24 | -0.95 | +1.5% |
| LK4, option income | 2023-02 | -0.63 | -1.2 | none | -0.63 | -0.63 | -1.7% |
| LK5, near and far months | 2008-03 | +0.04 | 0.2 | +0.03 | +0.04 | -1.51 | +0.2% |

The borrow fee decides each result:

| Trade | All months with no fee | Gain a year with no fee | All months at twice the fee | Fee with no gain |
| --- | --- | --- | --- | --- |
| LK1 | +1.34 | +2.0% | -1.98 | 4.2% |
| LK2 | +0.32 | +0.6% | -1.22 | 1.2% |
| LK3 | +0.73 | +3.0% | +0.01 | 6.1% |
| LK4 | +0.26 | +0.7% | -1.54 | 1.6% |
| LK5 | +0.30 | +1.7% | -0.24 | 3.4% |

- **The leak is there in all five.** With no borrow fee, each trade gains. A fee of 1% to 6% a year takes all of it.
- **Higher interest rates hurt the trades.** Cash from a short earns nothing under our rule. From 2023, LK2, LK3 and LK5 are far below 0.
- **LK3 and LK5 depend on 2020.** LK3 gained 17.2% in that year and LK5 gained 24.3%. LK5 then lost 15.3% in 2026.
- **LK1 is the nearest to a real trade.** It gained 1.4% in 2025 and 3.0% in 2026. It needs a true borrow fee well under 4.2%, and it has only four years.

The old crypto trusts, which we did not test, lost this much a year against a cheaper holding:

| Pair | Gap a year |
| --- | --- |
| `IBIT` over `GBTC` | 1.3% |
| `ETHA` over `ETHE` | 1.8% |
| `IBIT` over `BITO`, for comparison | 4.1% |

Those gaps are near the difference of the published fees, and they are too small to pay for a borrowed share.

**What it means:** the person who lends the share takes the leak. The next test must sell something that needs no borrowed share, such as a futures contract.

## The true borrow fees on one day

After the run, we read the fees that Interactive Brokers publishes for each share, in its file of 31 December 2026 at 22:44. They are for one day, and we have no history.

| Short side | Assumed fee | Mean fee | Median fee | Range | Fee with no gain |
| --- | --- | --- | --- | --- | --- |
| LK1, 17 of 18 funds | 5% | 12.9% | 9.5% | 3.8% to 61.7% | 4.2% |
| LK2, 13 funds | 3% | 4.6% | 2.8% | 0.7% to 14.8% | 1.2% |
| LK3, 20 funds | 3% | 12.1% | 9.8% | 0.7% to 38.9% | 6.1% |
| LK4, 13 funds | 5% | 3.9% | 3.8% | 1.0% to 8.1% | 1.6% |
| LK5, 2 funds | 3% | 2.3% | 3.1% | 1.5% to 3.1% | 3.4% |

- **The lenders know about the leak.** The mean fee is above the fee with no gain in four of the five trades. LK5 is the exception, and it has a t-statistic of only 0.2 at a fee of 3%.
- **The funds that lose most cost most.** The fee is 101% a year for `UVIX`, 36% for `VIXY` and 29% for `UVXY`, which all hold near-month futures on volatility.
- **The fee for `BITO` was 4.1%.** That is the same as its yearly gap to `IBIT`, so the trade on `main` has about no gain at this fee.

