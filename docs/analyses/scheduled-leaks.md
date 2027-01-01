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
