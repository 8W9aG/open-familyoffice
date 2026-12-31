# Opening Wide, Moving Fast — Polymarket Spread Dynamics

## Citation

Carl Jörnell and Vicente Perez (Lund), Oriol Saguillo (IMDEA Networks). [Code](https://github.com/vpercap-rg/polymarket-genesis-liquidity). Preprint, [arXiv 2612.35574v1](https://arxiv.org/pdf/2612.35574v1), 7 Aug 2026. [Opening Wide, Moving Fast — Polymarket Spread Dynamics](https://arxiv.org/abs/2612.35574v1).

## Status

**planned**. #3649 will compare filled and unfilled bids across contract conditions.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on incentives, sample construction, costs, spread tables and discussion. It did not rerun the study or inspect every figure.

## Summary

The authors align Dome order books with the first on-chain trade. They follow eight categories for 24 hours and split the effective half-spread into later price movement and maker revenue. Most narrowing occurs within one hour. High entry costs can coexist with little adverse selection.

| Setting | Finding |
| --- | --- |
| October 2025 through March 2026 | Roughly 160,000 contracts before the table-specific filters |
| Table 3, sports, 46,131 contracts | Median quoted spread of 3 cents at first trade and 3 cents after 24 hours |
| Economy, 332 contracts | 21 cents initially, 8 after six hours and 4 after 24 hours |
| Politics, 821 contracts | 8 cents initially and 2 after 24 hours |

## Where the claims go beyond the evidence

**Opening time differs from contract age.** The first execution need not coincide with listing. The next day says little about trading just before settlement.

**Incentives overlap.** The authors exclude recurring crypto microbets and note limited sports fee exposure after 18 February. They cannot isolate rewards for quotes from the effects of age. A one-cent minimum only binds under the applicable tick schedule.

## Use in this repo

**Compare fills by age.** Group bids by category and hours since the first trade in `open_familyoffice/betting/event_replay.py`. The replay requires a trade through the limit. A quoted spread gives no queue position.

**Avoid charging twice.** The execution price already captures part of the spread. Apply historical fees separately and use contemporaneous tick sizes. The registered trade data cannot reproduce every order book state.
