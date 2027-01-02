# The main portfolio with true fees on USD 100,000

**Answer: about 0.7 from 2018 with its fifteen members, and about 1.3 without the closed-end fund rule.** This is an estimate outside the harness, made on 2027-01-02. #5184 puts the same fees into the harness, and only that run can confirm it.

## The fault

The harness simulates each member on USD 100,000 or more, and the pool then scales the returns down. The broker takes at least USD 1 for each share order, or 1% of a small order. So a small slice pays far more than the record shows.

`closed-end-fund-discounts-within-type` sends about 5,000 share orders a year. The middle order is 0.07% of its money. With a slice of about USD 53,000, its extra fees are about USD 1,300 a year, which is 90% of all the extra fees.

## Method

- The returns and orders are the kept sleeves of `fifteen-sources-new-listings`, with whole dividends on short sales (#5170) and the new basket of listings (#5221).
- We charge each share order again at its true size: USD 0.005 a share, at least USD 1, at most 1% of its value. Each slice is its weight times USD 100,000. The account doesn't grow.
- A weight is the member's risk from the spec, divided by its volatility over the past 365 days. Weights change monthly and use only the past. When they need more than the whole account, they shrink together.
- The Sharpe ratio is from monthly returns over bills.

## Result

| Portfolio | 2011 to 2017 | From 2018 | From 2023 |
|---|---|---|---|
| 15 members, fees as the harness counts them | 1.38 | 1.46 | 1.08 |
| 15 members, true fees | 0.83 | 0.70 | 0.14 |
| **14 members, no closed-end fund rule** | **1.73** | **1.32** | **1.27** |
| 13 members, also no futures | 1.75 | 1.34 | 1.28 |

**The choice doesn't rest on the years from 2018.** At its true slice, the closed-end fund rule already had a ratio of −2.05 from 2011 to 2017. Someone who knew the fees in 2017 would have left it out.

**The range is wide.** For the 13 members, a bootstrap in blocks of six months gives a 90% range of 0.73 to 2.20 from 2018. The mean correlation between members is 0.07.

## What could make this too high

- This method gives 1.46 where the harness gives 1.81 for the same fifteen members. So it isn't an exact copy of the pool.
- The futures slice is about USD 2,200. No futures contract is that small. The 13-member row leaves it out.
- Some mutual funds ask for a large first purchase. `CMNIX` is an institutional class. We didn't check what the broker asks for.
- Results from 2018 helped to choose some members, such as the listings rule. The spec says so in `chosen_by_results`.
- The default borrow fee of a short sale is too low (#5182), and the interest on its cash is too high (#5183).

## What it means for the search

From 1.32, a ratio of 2.0 needs three new unrelated members with a ratio of 0.87, five with 0.67, or nine with 0.50. All of them need room in the same account. A new member must also trade rarely: at a slice of USD 10,000, an order of USD 1,000 pays at least 0.1%.
