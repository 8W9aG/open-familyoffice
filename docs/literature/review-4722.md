# Two-Sided Quoting on Rate and Compute Ladders

## Citation

Matys, @herman_m8, [strategy note](https://x.com/herman_m8/status/2136914947732877650) and [case notes](https://x.com/herman_m8/status/2136806583954759811), X, 26 December 2026 UTC.
The profile link contains a referral.

## Status

**not applicable**. The trade history cannot identify the maker’s quoting policy or qualifying depth.

## Read

On 31 December 2026, a model read both posts and the two strategy pages through FxTwitter and optical character recognition.
We did not check the video, reconstruct the wallet or recover its orders.

## Summary

Matys reconstructs the puravida wallet and proposes a quoting model.
For GPU rentals, estimate the monthly average conditional on known daily observations and update the remaining uncertainty daily.
Start policy markets from futures probabilities. Quote both outcomes below their respective fair values, reduce inventory imbalances and limit size.
Reward rules favor qualifying depth near the midpoint.

| Setting | Source finding |
| --- | --- |
| July 2024 through 24 December 2026 | 2,865 markets, 3,299 positions, 58,382 fills |
| Trading gains less fees | $67,900 less $4,200 |
| Rewards, rebates and yield | About $42,200 including $33,597 liquidity rewards |
| Net result / maximum drawdown | $105,918 / about $8,500 |
| Positive months | 26 of 30 |
| Markets with both sides held | 516 |

## Where the claims go beyond the evidence

**Holdings cannot reveal orders.** Opposite fills can occur at different times.
The author labels pricing, skew and sizing as reconstruction. A selected wallet gives no denominator of unsuccessful makers.
Incentives account for about two fifths of reported profit and may change.

## Use in this repo

**Separate fills from eligibility.** `registry/datasets/polymarket.yaml` has trades and resolution data without historical book depth.
A test needs quote timestamps, queue position, cancellations, reward schedules and correlated inventory limits across strikes.
Report net returns before and after rewards. #4597 also requires proof of paired execution.
A Kalshi replay would need its own fee and priority rules.
