# Who Provides Liquidity in Prediction Markets? Theory and Evidence from Polymarket

## Citation

Halil Ozturk, December 2026. The Crossref abstract gives no institutional affiliation. [SSRN preprint](https://doi.org/10.2139/ssrn.7827738). [Who Provides Liquidity in Prediction Markets? Theory and Evidence from Polymarket](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7827738).

## Status

**planned**. #3649 will measure filled and unfilled bids in contract replay.

## Read

On 2026-12-31, AI read the Crossref abstract. SSRN blocked the PDF. This provisional assessment cannot check the wallet classifier or its error rates.

## Summary

Ozturk combines soccer order books with executed trades. Passive makers bid for complementary tokens and redeem complete pairs for collateral. A matching model lets humans quote, trade immediately or abstain. It compares outcomes with and without passive merge makers.

| Setting | Finding |
| --- | --- |
| 51 live soccer matches | Wallets classified as automated supply an average 73% of executed maker volume. Merge makers account for 28 percentage points |
| Model removal at four points of a scoreless match | Matched volume falls 29–46%. Human replacement covers 39–42% of lost depth |

## Where the claims go beyond the evidence

**Classification is uncertain.** The abstract gives no identifying thresholds, validation labels or error matrix. Higher depth could attract automation. It does not establish causation. The author reports that the model overstates passive supply at intermediate prices.

**A pair needs both legs.** The abstract gives neither single-leg exposure frequency nor earnings after fees and rewards. Removing participants in a model cannot establish their profit.

## Use in this repo

**Check the data unit.** `registry/datasets/polymarket-wallets.yaml` records takers. `registry/datasets/polymarket-wallet-makers.yaml` adds maker identities. Neither alone reveals unfilled quotes or collateral redemption. Pair timestamps and token identities with book events and on-chain merges before classifying a wallet.

**Keep the fill assumption conservative.** `open_familyoffice/betting/event_replay.py` requires a trade through a resting bid. Estimate fill rates by activity and side. A soccer match cannot calibrate slower events or Kalshi’s queue.
