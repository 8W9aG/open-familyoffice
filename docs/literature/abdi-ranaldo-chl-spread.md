# A Simple Estimation of Bid-Ask Spreads from Daily Close, High, and Low Prices

**Citation.** Farshid Abdi and Angelo Ranaldo (both University of St. Gallen, Swiss Institute of Banking and Finance). "A Simple Estimation of Bid-Ask Spreads from Daily Close, High, and Low Prices". *The Review of Financial Studies* 30(12), 2017, pp. 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084). Received 17 July 2016, published 26 August 2017. The journal's HTML text is open under a CC BY 4.0 licence. The PDF is for subscribers only. An Internet Appendix is a ZIP file on the journal's page. The paper releases no code. The Swiss National Science Foundation funded the work (grants 159418 and 154445). Crossref lists no retraction or correction on 2026-12-09. `open_familyoffice/costs/spreads.py` cites the working paper (Swiss Institute of Banking and Finance, WP 2016/04). I did not compare that version with the journal's.

**Status.** **Used.** `open_familyoffice/costs/spreads.py` (#255) implements the paper's Eq. 10 and Eq. 11. The harness charges the result to every ticker that has no quoted spread in the registry. The issue says that this sets most stock costs. Since #2302, the S&P 100 stocks pay a quoted spread from 2013, so the estimate now sets their costs only before 2013.

**Read.** Read on 2026-12-09 through a subagent, from the journal's open HTML page. The subagent read the whole text in the authors' words. That covers sections 1 to 5, Tables 1 to 10, Appendices A to C and the footnotes. Figures 1 to 8 came back only as captions. No one read the PDF, the Internet Appendix or the SSRN page (HTTP 403). I did not read the source myself. The formulas below are the subagent's transcription of the page's LaTeX. I checked them against `spreads.py`.

## Summary

**Claim.** A spread estimate from the daily close, high and low ("CHL") tracks the TAQ effective spread better than other estimates from daily data. The authors write that it "generally provides the highest cross-sectional and average time-series correlations with the TAQ effective spread benchmark". When end-of-day quotes exist, the closing quoted spread is better.

**Method.**

- **The model.** The efficient log-price is a geometric Brownian motion. The close is the efficient price plus or minus half the spread, with a direction independent of the price, as in Roll (1984). The high is a buy and the low is a sell, so the mid-range η = (h + l)/2 has no spread in it.
- **The estimator.** Theorem 1 gives s² = 4E[(cₜ − ηₜ)(cₜ − ηₜ₊₁)] (Eq. 9). Appendix B shows that a price move overnight cancels out. Appendix C relaxes the rule that the high is a buy and the low a sell.
- **Negative estimates.** A sample can give a negative product. The authors list three fixes: set a negative monthly estimate to 0 (Eq. 10), set each negative two-day estimate to 0 and average (Eq. 11), or drop negative estimates. "Numerical simulations and empirical comparisons with the TAQ data indicate that the first two approaches provide better outcomes."
- **The default.** The two-day version (Eq. 11). It "increases the bias", but it "provides better results in terms of higher correlation with the high-frequency benchmark". A month needs at least 12 applicable days.
- **Simulations.** A price with a daily volatility of 3%, one-minute trades over a 390-minute day, and 10,000 months of 21 days. True spreads of 0.5% to 8%, with fewer visible trades, random spreads and overnight moves.
- **Data.** Common stocks on NYSE, AMEX and NASDAQ. The benchmark is the TAQ effective spread, 2|P − M|/M. Daily TAQ gives it from October 2003 to December 2015 (147 months), and Monthly TAQ from 1993 to 2003.
- **Baselines.** Roll (1984), Hasbrouck's Gibbs sampler, EffTick, Corwin and Schultz's high-low estimate (HL), FHT, and the CRSP closing quoted spread (CRSP_S).
- **Metrics.** The monthly cross-sectional correlation, each stock's time-series correlation, the RMSE, and partial correlations.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Pooled stock-months, Daily TAQ 2003–2015 (Table 3) | mean TAQ effective spread, and mean CHL two-day | 0.82%, and 1.39% |
| The same (Table 3) | median TAQ, and median CHL two-day | 0.27%, and 1.02% |
| The same (Table 3) | correlation with TAQ: CHL two-day, HL two-day, CRSP_S | 0.745, 0.660, 0.957 |
| The same (Table 3) | share of CHL monthly estimates at or below 0 | 33.96% |
| Pooled regression of TAQ on CHL two-day | intercept, slope, R² | −0.29%, 0.8053, 56% |
| Most-traded quintile, 157,166 stock-months (Table 4) | correlation: CHL, HL, CRSP_S | 0.529, 0.557, 0.912 |
| Least-traded quintile (Table 4) | correlation: CHL, HL | 0.820, 0.762 |
| Largest size quintile (Table 5) | cross-sectional correlation: CHL, HL | 0.439, 0.494 |
| Largest size quintile (Table 6) | time-series correlation: CHL, HL | 0.417, 0.456 |
| All stocks (Table 7) | RMSE: CHL, HL, CRSP_S | 0.0104, 0.0107, 0.0043 |
| NYSE (Table 7) | RMSE: CHL, HL, FHT | 0.0089, 0.0077, 0.0030 |
| Monthly TAQ, 2001–2003 (Table 9) | cross-sectional correlation: CHL, CRSP_S | 0.860, 0.927 |
| Deciles of trades (text on Figure 4) | mean bias of CHL | −80 to +84 bp |
| Simulation, true spread 0.5%, daily volatility 3% (Table 2, Panel A) | bias of CHL two-day, and of CHL monthly | +0.7 and +0.2 percentage points |
| Simulation, true spread 1% (Figure 3) | CHL estimate with 5 to 390 trades a day | 127 to 132 bp |

Section 5 says that the closing quoted spread is the best daily proxy when it exists. This is "especially true" from 2001. Section 4 applies CHL back to 1926 on NYSE and to 1962 on AMEX.

## Where the claims go beyond the evidence

**Correlation is not level.** The paper ranks estimators mainly by correlation. A cost model needs the level. The pooled CHL mean is 1.39% against TAQ's 0.82%, and the medians are 1.02% against 0.27%. The text does not discuss this gap. The slope of 0.81 and the intercept of −0.29% also say that CHL runs high.

**The estimate overstates a small spread.** In Table 2, a true spread of 0.5% with 3% daily volatility gives a two-day estimate about 1.2%. The bias falls as the spread grows. So the estimate is mostly volatility when the spread is small next to it. The paper simulates no spread below 0.5%, which is where large US stocks trade after decimalisation.

**Large stocks are where it is weakest.** For the largest and most-traded stocks, CHL loses to HL on correlation (Tables 4 to 6). The abstract's "generally" hides this. The authors state it in the text.

**Only US stocks.** All the evidence is on NYSE, AMEX and NASDAQ stocks. The paper says nothing on FX, futures, commodities, crypto or intraday bars.

**Fixed choices.** The 12-day minimum, the 40% filter on TAQ spreads and the default correction stay fixed in the main text. The Internet Appendix may vary them. I did not read it.

**A small inconsistency.** Table 10, Panel B bolds HL for β₃ (0.879 against CHL's 0.856), but the text says that CHL wins there.

**Credit.** The authors say that the two-day version adds bias. They say that the quoted spread is better when it exists. They name their assumptions and relax two of them in appendices.

## Use in this repo

**`spreads.py` follows the paper.** It implements Eq. 11 as the default and Eq. 10 as `correction="monthly"`, and it sets a negative product to 0, as the paper does. Each month reads only its own pairs, and `lagged` moves the estimate a month later. Two choices differ. The repo needs 10 two-day pairs (`MIN_PAIRS`), where the paper needs 12 applicable days. The repo also divides by the number of pairs, not the days in the month. Both are small.

**The paper supports the repo's quotes.** The paper's own advice is to use a quoted spread when one exists. `quotes.py` (#841, #1175) does this for liquid funds and currency pairs, and #2302 for S&P 100 stocks from 2013. The repo found the same bias as Table 2. `quotes.py` records that the estimate puts SPY at 25 to 45 bp, where its quoted spread is under 1. `registry/README.md` records about 65 bp from the estimate in #2092's replays of S&P 100 stocks. The SEC's 2013 file gives those stocks a median of 2.5 bp.

**The estimate can't be trusted for large stocks.** Table 3's means and Table 2's simulation agree with the repo's measurements. So any large stock that still pays the estimate pays too much. That covers the S&P 100 stocks before 2013 and any stock with no quote. #2363 holds the first. A verdict that changed when #2302 replaced the estimate rested on the estimate's bias, not on a measured cost.

**Not for other markets or hourly bars.** The paper tests only daily US stock bars. #1175 found that on hourly bars of GLD, SLV, USO and EURUSD a random walk gives the same estimate. #1659 holds the same problem for futures. The paper gives no support for the estimate there.

**What would change.** A better estimator from daily bars would lower the cost for stocks with no quote. Ardia, Guidotti and Kroencke's (2024) EDGE estimator also uses the open. I have not read it. #2376 reviews it and compares it with CHL on the S&P 100 stocks, against the SEC's 2013 quotes.
