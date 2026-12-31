# Two horizons for Bitcoin prediction markets

## Citation

0xLing, @BrunoFe54424888, [Chinese-language X post](https://x.com/BrunoFe54424888/status/2134191234252243349), 19 December 2026 UTC. The issue records a paid partnership. The profile link includes a referral.

## Status

**not applicable**. The timing assumptions and missing quote history prevent a faithful test of either rule.

## Read

On 31 December 2026, a model read the post through FxTwitter in Chinese. We did not check the video, complete wallet ledger, transfers or account ownership.

## Summary

The author describes updating Bitcoin direction beliefs with funding and open interest.
A positive overnight futures return with negative funding favors an upward bet between eight and noon.
A faster rule buys complementary claims below par or sizes cheap directional bets using Kelly weights.

| Setting | Source finding |
| --- | --- |
| Claimed one-month account change | $1,200 to $275,038 |
| Longer / shorter contract windows | Four hours / five minutes |
| Directional entry with trend confirmation | Below $0.15 |
| Paired entry | Combined price below $1 |

## Where the claims go beyond the evidence

**No posterior.** The author provides no prior, likelihood, time zone or trend definition.
Account growth need not equal profit. Both legs must execute in equal size under matching settlement rules.
Fees and failed fills can erase a nominal discount.

## Use in this repo

**Compare the actual inputs.** `registry/strategies/crypto-funding-four-hours-runup.yaml` uses a 72-hour price rise above 5% and scheduled funding times.
It does not condition on negative funding.
`registry/strategies/polymarket-btc-daily-fair-value.yaml` uses daily contracts and hourly volatility.
`registry/datasets/polymarket.yaml` provides trades without historical quotes. It cannot establish simultaneous execution.
