# Wash trades in NFT collections, and what became of the largest (#1711)

The `nft` market holds collections of tokens on Ethereum. Its prices come from the sales on OpenSea and Blur, as the chain records them. NFT volume is known for wash trades, which a trader makes with themself to fake a price or to earn rewards. This page measures them, and follows each year's largest collections to today.

## Decisions

**The market is data, not a strategy.** No regulator oversees the marketplaces, so each ticker has `tradable: false`, by the rule of #1701.

**Suspected wash trades were 27% of Blur's volume in 2023, and 5% of OpenSea's.** Use `volume_eth`, which leaves them out, and never the raw volume.

**Most large collections lost nearly all their price in ETH.** The 20 largest of 2022 now sell at a median of 3% of that year's price. A study that starts from the collections that people know today would miss this.

## The sources and the terms

- **The chain only.** The sales come from AWS's public copy of Ethereum, which needs no key. No data comes from OpenSea's API, so its terms put no limit on what the site shows.
- **The span.** 2,186 days, from 2021-01-01 to 2026-12-26, and 49.7 million sales of ERC-721 tokens for ETH.
- **The tickers.** For each year, the 20 contracts with the most volume that no rule flags. That gives 64 collections. The rule was fixed before any volume was read.

## The rules

`open_familyoffice/nft/wash.py` flags a sale by the first of these that holds. Each rule reads only earlier sales.

| Rule | The sale is flagged when |
| --- | --- |
| self | the seller is the buyer |
| returned | the buyer sold the same token in the 30 days before |
| pair | the two wallets traded with each other in the collection at least twice in the 30 days before |
| price | the price is over 10 times the median of the 7 days before, or under a tenth of it |

The first three are the suspected wash trades. The page counts the last apart, because many of those sales are honest. Examples are a rare token, and a contract such as Art Blocks that holds many projects.

## The wash share

Each row covers every ERC-721 collection, not only the tickers. The shares are of the volume in ETH, but for the column of sales.

| Year | Venue | Sales | Volume, ETH | self | returned | pair | Wash, of volume | Wash, of sales | Far prices |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2021 | OpenSea | 5,909,216 | 3,657,785 | 3.8% | 0.1% | 2.1% | 6.0% | 4.8% | 12.7% |
| 2022 | Blur | 625,902 | 509,308 | 1.7% | 10.6% | 15.3% | 27.6% | 21.2% | 1.2% |
| 2022 | OpenSea | 20,389,684 | 7,285,974 | 0.0% | 2.1% | 1.4% | 3.5% | 7.1% | 4.6% |
| 2023 | Blur | 4,123,646 | 4,106,199 | 0.1% | 10.2% | 17.0% | 27.3% | 26.8% | 1.7% |
| 2023 | OpenSea | 6,971,177 | 1,552,340 | 0.2% | 1.4% | 3.4% | 4.9% | 12.0% | 15.1% |
| 2024 | Blur | 1,701,994 | 1,254,918 | 0.0% | 2.9% | 8.1% | 11.0% | 22.4% | 0.7% |
| 2024 | OpenSea | 1,582,743 | 373,536 | 0.1% | 0.7% | 3.2% | 3.9% | 13.3% | 6.9% |
| 2025 | Blur | 428,540 | 322,743 | 0.0% | 1.1% | 4.3% | 5.4% | 22.7% | 0.8% |
| 2025 | OpenSea | 2,776,013 | 475,152 | 0.0% | 4.2% | 8.6% | 12.8% | 26.0% | 4.6% |
| 2026 | Blur | 94,648 | 53,512 | 0.0% | 1.5% | 3.1% | 4.6% | 24.7% | 3.7% |
| 2026 | OpenSea | 5,107,041 | 184,027 | 0.1% | 3.8% | 8.4% | 12.2% | 32.6% | 6.4% |

- **Blur's share was highest in 2022 and 2023.** It fell from 27% to 5% by 2025. Blur paid traders rewards in the first years (#1711). This page doesn't test that the rewards were the cause.
- **OpenSea's share rose to about 12% in 2025 and 2026,** when its volume was far lower.
- **One sale is most of OpenSea's 2021 share.** A wallet sold a token to itself for 139,000 ETH. Without it, the share is 2.3%.
- **By count, the share is higher in most rows.** Many flagged sales are of cheap tokens.

**A fix came after the first result.** The first measure flagged 41.5% of Blur's volume in 2023 and 40.5% in 2024. A token bought with a loan goes to Blend, Blur's lending contract, and the rules took Blend for one trader. The rules now leave it out, which gives 27.3% and 11.0%. The thresholds didn't change. Of the 400 addresses with the most volume, on every third day to 2025-06-30, Blend was the only contract.

## What became of the largest collections

Each row takes the 20 largest collections of a year. It compares the usual price of the last 90 days with that of the year. The usual price is the median of the daily medians, in ETH. A collection with no sale counts as zero.

| Top 20 of | Median of price now over price then | Below a tenth | Higher than then | No sale in 90 days |
| --- | --- | --- | --- | --- |
| 2021 | 0.06 | 15 | 2 | 1 |
| 2022 | 0.03 | 19 | 0 | 2 |
| 2023 | 0.13 | 8 | 0 | 0 |
| 2024 | 0.13 | 5 | 0 | 1 |
| 2025 | 0.30 | 3 | 0 | 0 |
| 2026 | 0.84 | 0 | 2 | 0 |

- **A row with no sale isn't always a dead collection.** Some moved to a new contract, whose sales aren't here.
- **The prices are in ETH.** In dollars, the change also has the move of ETH-USD.
- **The list of a year is known only at its end.** A collection gets into it because its volume was high, often near its highest price. So the falls are larger than those of a collection picked beforehand.

## What the data can't show

- **Two wallets with one owner.** The rules don't follow the ETH between wallets, so the wash share can be too low.
- **Honest sales that look like wash trades.** Two active traders can meet three times in a month. So the share can also be too high. No labelled set of wash trades was used to check it.
- **The buyer behind a loan from Blend.**
- **Other places.** LooksRare, X2Y2 and CryptoPunks' own market aren't here yet (#4541). The first two paid rewards for volume.
- **A price at which to buy.** `low_eth` is a price at which tokens were sold, not the lowest ask (#4540).

## Reproduce

`scripts/nft_collections.py` has each step. `pull` downloads about 530 GB. The day files are on the project's private Volume, under `nft/sales/`.

```bash
uv run python scripts/nft_collections.py pull --store <folder>
uv run python scripts/nft_collections.py measure --store <folder> --until 2026-12-26
uv run python scripts/nft_collections.py fates --store <folder>
```

The output is in [nft-collections.jsonl](nft-collections.jsonl) and [nft-collection-fates.jsonl](nft-collection-fates.jsonl).
