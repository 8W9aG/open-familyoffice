# Bullish Sentiment on Price Upward Trend: A Netnographic Study of Cryptocurrency Communities

## Citation

Lady Joanne Tjahyana, Petra Christian University. k@ta 26, special edition, 53–62, March 2024. [Bullish Sentiment on Price Upward Trend: A Netnographic Study of Cryptocurrency Communities](https://pdfs.semanticscholar.org/895f/f6e9149c2ed078193939238740c3fb15c578.pdf).

## Status

**planned**. #3711 proposes collecting LunarCrush observations in real time.

## Read

An AI assistant read the PDF abstract, LunarCrush selection procedure, tables and examples on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Bullish comments and rising coin prices can diverge within the same day.

**Method.** The author selects rising coins in LunarCrush and classifies influencer messages into five groups. Price and sentiment changes share a 24-hour window.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| December 2021 through January 2022 | 303 upward observations from 264 coins |
| Gains above 50% | Eight coins |
| Falling bullish sentiment despite gains | 62 coins with gains from 0.4% to 66.8% |
| Table 3 examples | ONE gained 15.3% as sentiment fell 69.8%. AVAX gained 3.9% as sentiment fell 69% |

## Where the claims go beyond the evidence

**Selection on returns.** The sample omits falling prices. Repeated FLOW observations need separate timestamps. No next-day strategy follows from contemporaneous cases.

## Use in this repo

**Connection.** `docs/literature/lunarcrush.md` describes the provider. #3711 needs historical sentiment for losers as well as winners.

**Test.** Freeze the coin universe before measuring attention. Compare next-day returns after falling and rising sentiment against price momentum alone. Include fees, delistings and missing social observations.
