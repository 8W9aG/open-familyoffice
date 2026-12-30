# Does a low correlation find strategies that help? (2026-12-31)

The home page now has a map of the strategies by the correlation of their weekly returns. The maintainer asked if it can choose new strategies. This page tests that on the records of main.

## The test

It takes 1,268 strategies with returns through 2018 to November 2026. It leaves out the 15 members of `fifteen-sources-new-listings` and their families. Each group is chosen on 2018 to 2021 and measured from 2022. A strategy helps when its Sharpe ratio is higher than its correlation with the portfolio times the portfolio's ratio.

| Chosen on 2018 to 2021 | Strategies | Median Sharpe ratio from 2022 | Share that help |
| --- | --- | --- | --- |
| All | 1,268 | +0.15 | 35% |
| Lowest correlation with the portfolio | 100 | -0.17 | 34% |
| Most alone on the full distances behind the map | 100 | -0.51 | 25% |
| Highest Sharpe ratio | 100 | +0.31 | 36% |
| Correlation under 0.15 and a top-fifth Sharpe ratio | 36 | +0.58 | 67% |

- **A low correlation alone finds nothing.** Many strategies are alone because they earn nothing.
- **The last row looks better than it is.** Most of its strategies hold Eli Lilly or Nvidia. Their authors chose these shares after they had risen, so the years from 2022 aren't a clean test.
- **Correlation lasts better than profit.** Its rank correlation between the two periods is 0.64. For the Sharpe ratio, it is 0.35.
- **The strategies are few separate bets.** They move like about 15 independent ones.

## One rule that would pass 2.0 on paper

`property-funds-own-discount-pairs` would lift the portfolio from 1.89 to between 2.02 and 2.30 from 2018, by its size. It isn't added. The years since 2018 chose it, from hundreds of records, and its ratio before 2018 is -0.21.
