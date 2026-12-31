# Essays on the Impact of Social Media on Cryptocurrency Returns: Cross-platform Analysis

## Citation

Yanchen Dai, Cardiff University, PhD thesis, 2025. [Essays on the Impact of Social Media on Cryptocurrency Returns: Cross-platform Analysis](https://orca.cardiff.ac.uk/id/eprint/180308/).

## Status

**planned**. #3711 proposes dated social attention data for testing this relationship.

## Read

An AI assistant read the Cardiff abstract, introduction, chapter summaries and opening empirical sections of the accepted PDF. It did not inspect every appendix on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Search activity carries longer-term information while social attention has stronger short-term effects.

**Method.** Dai uses an autoregressive distributed lag error correction model and time varying vector autoregressions. Sources include Google, Wikipedia, Reddit, YouTube and X.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 12 September 2019 to 10 February 2023 | Nine coins and 14 attention measures |
| Main panel | Bitcoin, Litecoin, Monero, Ethereum Classic, Ethereum, Cardano, Polygon, Binance Coin and Ripple |
| Later influencer analysis, 1 January 2023 to 20 December 2024 | Bitcoin, Ethereum, Dogecoin and Shiba Inu |

## Where the claims go beyond the evidence

**Different horizons.** The findings cannot rank search above social media for every horizon. The sections reviewed do not establish a profitable trading rule after fees.

## Use in this repo

**Connection.** `registry/datasets/wikipedia-pageviews.yaml` covers one input. `docs/literature/lunarcrush.md` addresses a different social aggregate. Substitution changes the hypothesis.

**Test.** Compare lagged page views and social measures on identical coin dates in #3711. Freeze page aliases, use release delays and compare net results against lagged returns alone.
