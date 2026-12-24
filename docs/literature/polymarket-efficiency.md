# How Efficient Are Prediction Markets? Evidence from 766 Million Polymarket Trades

**Citation.** Stylianos Kampakis (Tesseract Academy, London), Jiaqi Sun and Nikan Firoozye (Department of Computer Science, University College London). "How Efficient Are Prediction Markets? Evidence from 766 Million Polymarket Trades". arXiv [2612.15568](https://arxiv.org/abs/2612.15568) v1, q-fin.ST, CC BY 4.0. Preprint, no venue given. The data are the Hugging Face "SII Polymarket dataset" and a "Telonex microstructure export (26 June 2026)". The paper links no code and no data of its own. It discloses no funding and no use of tools.

The arXiv page gives the submission date as 7 September 2026, but an identifier that starts with 2612 belongs to December 2026. The pages do not resolve this mismatch. The abstract page says "after fees and spreads", and the HTML abstract says "after fees and half-spreads".

**Status.** **Not applicable.** The sample leaves out "mechanical, short-horizon automated 'Up/Down' series", so it has none of the daily Bitcoin markets that the repo's Polymarket rules trade. It reports no number for crypto markets. Its trading tests charge a flat 2% fee, not Polymarket's fee schedule. So the paper changes no rule, cost model or market filter here. One idea carries over, under *Use in this repo*: weight a cross-market test by the volume a stake can fill.

**Read.** Read on 16 December 2026 through a web-fetch subagent, from the abstract page and the arXiv HTML of v1. The HTML came back complete, in the source's own text: the abstract, sections 1 to 5 with Tables 1 to 4, and the references. The paper has no appendices. I did not see Figures 1 to 7 as images, only their captions. I did not read the PDF. No number here comes from a figure.

## Summary

**Claim.** Polymarket's prices are informative and close to calibrated in liquid markets. The errors gather in thin markets. A machine-learning model adds nothing to the price, and every taker strategy that the authors test loses after fees and the half-spread. The authors call the market "remarkably informationally efficient in liquid, economically active markets".

**Method.**

- **Data.** 766,412,707 on-chain `OrderFilled` transactions and 1,019,069 market records, 21 November 2022 to 4 May 2026. Also full Level-2 and Level-3 books for 1,233 markets from the Telonex export.
- **Universe.** Standard event markets created from 21 November 2022 to 30 April 2026. Each has traded volume and a final price of 0.95 or more for one outcome. The automated "Up/Down" series are out. That leaves 491,202 markets, frozen before the tests. Markets from 2025 and 2026 make up about 96%.
- **Snapshots.** The last trade price at or before each horizon. The horizons are 30, 14 and 7 days, and 72, 24, 6 and 1 hours, before the listed close. A snapshot is "fresh" when its trade is at most 48 hours old. There are 1,401,619 market-horizon observations.
- **Metrics.** Expected calibration error (ECE) over price bins, and a signed gap for each bin: the realised frequency less the mean price. The Brier score, with Murphy's decomposition, and the Brier skill score (BSS) against the base rate. Count weighting counts each market once. Volume weighting weights each market by its "pre-cutoff committed volume". The paper gives no formula for the volume weight.
- **Clocks.** The paper measures calibration against four clocks. They are the listed close and the time the winner first crosses 0.80. The others are the time the price leaves the band 0.30 to 0.70 for good, and the last move larger than 15 points.
- **Model.** LightGBM on price dynamics, trade age, volume and category, trained before 1 January 2026 and tested on 228,809 observations in 2026. The only baseline is the market price.
- **Trading tests.** Taker signal families on the Telonex books, charged "a 2 % fee and half-spread cost". A maker test uses "an assumed fill model with adverse-selection buffers". The paper does not say how it measured the spread, how orders fill, or how long a position is held.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| 24 hours before close, markets of 2 days or less (N = 129,582) | BSS | 0.28 |
| Same, 2 to 7 days (N = 142,819) | BSS | 0.50 |
| Same, 7 to 30 days (N = 110,424) | BSS | 0.69 |
| Same, over 30 days (N = 46,359) | BSS | 0.91 |
| All horizons (abstract) | BSS | 0.54 to 0.73 |
| 7 days before close, least liquid quartile | ECE | over 3.0 pp |
| Same, most liquid quartile | ECE | below 1.0 pp |
| Fresh snapshots only | thin less thick ECE gap | 2.33 pp to 2.01 pp |
| 7 days before, price 0.90 to 0.95, count-weighted | signed gap (95% CI) | −12.3 pp (−14.6 to −10.2) |
| Same, volume-weighted | signed gap | +6.3 pp |
| 7 days before, price 0.80 to 0.90, count, volume | signed gap | −6.6 pp, +9.0 pp |
| 7 days before, price 0.70 to 0.80, count, volume | signed gap | −3.4 pp, +2.8 pp |
| 7 days before, price 0.05 to 0.10, count, volume | signed gap | +3.4 pp, +1.1 pp |
| Sports, price 0.90 to 0.95, count-weighted | signed gap | −6.9 pp |
| 20,725 markets, listed-close clock, 30 days to 1 hour | core ECE | 1.11 to 0.39 |
| Same, last-material-move clock | core ECE | 3.02 to 5.20 |
| 2026 holdout, LightGBM against the price | AUC | 0.9554 against 0.9563 |
| Same | Brier | 0.07784 against 0.07710 |
| Taker, full book, after fee and half-spread | thin-book favourite (N = 32), imbalance (N = 203), wide-spread reversal (N = 140) | −53.4%, −14.6%, −16.1% |
| Taker, 25 levels, same | the same three (N = 30, 209, 146) | −50.2%, −19.3%, −19.7% |
| 2025 to 2026, fade favourites, back long shots | equal stakes | +25.0%, +20.6% |
| Same | stakes weighted by liquidity before entry | −50.7%, −25.5% |
| Maker, cap of $10, $15, $20, $100 a market | net return | +11.93%, +1.27%, −4.94%, −24.43% |

A negative gap means that the price overstates the chance. So, counted market by market, favourites are overpriced and long shots underpriced 7 days out. Weighted by volume, favourites are underpriced. In sports, the median favourite market at 0.90 to 0.95 had "only $37 of trading volume". The thin-book favourite signal "yielded +100% in-sample", which the authors put down to "severe data overfitting".

## Where the claims go beyond the evidence

**The abstract's BSS range has no source in the body.** The abstract gives 0.54 to 0.73 "across all horizons". Table 1 gives 0.28 to 0.91 at one horizon, and no table gives the range.

**The trading tests are small and their costs are vague.** Each taker family has 30 to 209 trades in the holdout. The fee is a flat 2%, which is not Polymarket's schedule. Polymarket charged no fee on most markets for much of the sample, and its taker fee is a curve in the price (`open_familyoffice/costs/costs.py`). The paper gives no spread estimate, fill rule or holding period. So the −14% to −53% shows that these signals fail, but not by how much under real costs.

**The equal-stake and liquidity-weighted returns have no setting.** The text does not say whether +25.0% and −50.7% are in sample or out, or how long a position lasts.

**The volume weight is not defined.** The sign flip from −12.3 pp to +6.3 pp is the paper's most striking number. Its volume-weighted gaps have no intervals, and the weight has no formula.

**No correction for many comparisons.** The paper reads many bands, horizons, clocks and quartiles, with intervals only for Table 3's count-weighted gaps. It gives no seeds and no bootstrap, and the model's AUC has no interval.

**The universe drops the most traded series.** The automated "Up/Down" series are out, so "Polymarket is efficient" applies to standard event markets only. The paper reports no category for crypto.

**Credit.** The authors froze the universe before the tests and joined each price backwards in time, so a snapshot uses only trades before it. They test the model on a later year. They state that the maker edge "cannot be interpreted as scalable alpha", because they cannot check queue position, cancellations or adverse selection.

## Use in this repo

**It does not test the repo's Polymarket rules.** Every Polymarket unit here trades Bitcoin markets: the daily up-or-down series, or the weekly, monthly and yearly price markets. The paper drops the up-or-down series and reports nothing for crypto. All 18 `polymarket-btc-*` units are rejected, for example `polymarket-btc-daily-favourites` with a Sharpe ratio of +0.93 and `polymarket-btc-daily-quiet-flow-fade` with +1.00. The paper neither supports nor counts against them.

**The sign flip warns against count-weighted tests across markets.** A rule that bets the same stake in each of many markets earns the count-weighted gap. Most of those markets are too thin to absorb the stake. The paper's own example: equal stakes on faded favourites made +25.0%, and stakes weighted by liquidity lost 50.7%. The repo already guards against this. `fill` in `open_familyoffice/betting/contract_fills.py` fills only up to the size of later taker trades on the same side, less the revert haircut. So an untradable market fills little or nothing. Each repo rule also trades one liquid series, not a cross-section. A future rule that trades many Polymarket categories should keep this fill rule. Its write-up should give its result weighted by the volume it filled.

**The weighting that our evaluation uses.** The issue asks which weighting the repo uses. The harness weights by money: each unit's return is the bankroll's return, and a fill is capped by the volume traded. That is closer to the paper's volume weighting than to its count weighting. So the count-weighted −12.3 pp is not evidence against the repo's favourites rules.

**The fee model is not a guide for #2513.** The paper charges a flat 2%. The repo's crypto curve, `polymarket-economics`, charges 0.01 × C × p × (1 − p) for C contracts at price p. That is 0.01 × (1 − p) of the stake, or 0.5% at a price of 0.5. Each dated model in `costs.py` charges nothing before its start date. #2513 needs Polymarket's own coefficients for each date, which this paper does not give.

**No volume threshold to adopt.** The paper reports calibration by volume quartile, but gives no dollar boundaries for the quartiles, and no threshold. So there is no number to use as a market-selection filter. The repo's flow-fade rules already set their own `min_volume` before any test, for example 1,000 contracts in `polymarket-btc-daily-quiet-flow-fade`.

**It agrees with the other Polymarket reviews.** A model on price features does not beat the price, as `polymarket-btc-daily-fair-value` found when its model's chance scored worse than the last price. Takers lose and small makers can earn, as on Kalshi (`kalshi-makers-takers.md`). Calibration improves near the listed close, as on Intrade (`prediction-market-calibration.md`). Copying informed wallets stopped paying within seconds (`polymarket-market-selection.md`).

**No follow-up issue.** The paper bears on no market that the repo trades, and the one idea that carries over is already in the fill rule.
