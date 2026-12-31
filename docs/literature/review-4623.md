# Momentum Warns You Before It Crashes

## Citation

Iván Blanco, Noax Capital, 18 December 2026. [Momentum Warns You Before It Crashes](https://www.noaxcapital.com/research/momentum-with-managed-risk).

## Status

**Planned.** #5061 will check the sizing rule under leverage constraints.

## Read

On 2026-12-31, AI read the web article, method, figures’ captions and limitations. I did not reconstruct the factor portfolios.

## Summary

**Claim.** Reducing exposure after turbulent momentum returns softened two crashes in US factor history.

**Method.** Scale the Kenneth French long-short momentum factor monthly by target volatility divided by its prior 126-day volatility. Match full-sample risk at 16.3% annually. Repeat on market and value.

| Setting | Finding |
| --- | --- |
| 1927 to October 2026 | Sharpe 0.45 to 0.87, worst month −53% to −27%, maximum drawdown −78% to −40% |
| After 2011 | Sharpe 0.17 to 0.37, return t statistics 0.6 and 1.4 |
| Exposure | 0.25 to 4.2 times, above twice in 19% of months. A twofold cap retains 0.83 Sharpe |

## Where the claims go beyond the evidence

**Limits.** The author acknowledges gross returns and weak later evidence. Equalising risk over all years preserves Sharpe under constant rescaling but uses future information for actual exposure. The volatility quintiles also use the whole sample.

## Use in this repo

**Application.** With `registry/datasets/french-library.yaml`, measure volatility on the factor return itself. Scaling each holding separately changes the spread. Fix the target before testing, compare onefold and twofold caps and charge turnover, financing and borrow. A long-only ETF cannot replicate the short leg.
