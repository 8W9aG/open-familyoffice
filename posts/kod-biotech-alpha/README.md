# From USD 164 to USD 4 to USD 121: What a Quantitative Deep Dive on Kodiak Sciences (KOD) Teaches About Biotech Alpha

Kodiak Sciences (`NASDAQ: KOD`) is a textbook test case for clinical-stage biotech investing. Its shares fell from above USD 164 in 2021 to a USD 4.70 average in 2023, then climbed past USD 121 in December 2026. We reviewed the biotech finance literature and registered `KOD` alongside `REGN`, `EYPT`, `OCUL`, and `XBI`. We also added an Alpha Vantage historical options pipeline and tested six strategies plus a three-experiment study. Plain momentum, pullback proxies, weekly options IV-spread timing, and sector beta hedges all failed to control binary trial risk. Only two mechanisms held up: following 10% specialist Form 4 owners and sizing with inverse-volatility or 5%-capped quarter-Kelly weights.

## The KOD arc and microstructure

In early 2021, `KOD` traded above USD 164 on Phase 1b enthusiasm for its retinal biologic. Its 2022 Phase 2/3 DAZZLE miss in wet AMD and 2023 GLEAM and GLIMMER setbacks in DME erased over 95% of its value. In 2026, three Phase 3 wins reversed the story. GLOW2 succeeded in diabetic retinopathy in March. In September, DAYBREAK succeeded in wet AMD for both Zenkuda (54% on six-month dosing) and KSI-501, lifting the stock over 170% in one day. In December, PEAK succeeded for Keyzelody (`KSI-101`) in inflammatory macular edema.

Management used that rally to close a USD 504 million follow-on offering at USD 126 per share. Pro-forma cash now exceeds USD 620 million, and market capitalization sits near USD 8 billion. Specialist biotech fund Baker Bros. Advisors owns 33% to 35% of the shares and holds a board seat. Institutional ownership exceeds 70%, while short interest sits near 20% of the public float (about 9.6 days to cover).

## What the empirical literature predicts

Six peer-reviewed finance findings frame systematic trading around `KOD`:

- **Ophthalmology base rates:** Wong, Siah, and Lo (2019, *Biostatistics*) report a 74.9% Phase 3-to-approval rate in ophthalmology. That compares with 59.0% across all indications and about 35.5% in oncology.
- **Binary event asymmetry:** Sharma and Lacey (2004) and Hwang (2013) document pre-catalyst drift paired with sharp, asymmetric losses on trial failures.
- **Post-catalyst equity offerings:** Corwin (2003, *Journal of Finance*) shows that equity offerings after steep run-ups trade at temporary discounts before stabilizing.
- **Informed options flow:** Cremers and Weinbaum (2010) and Bohmann and Patel (2022) find that call-minus-put IV spreads forecast stock returns around FDA events.
- **Opportunistic specialist insiders:** Cohen, Malloy, and Pomorski (2012, *Journal of Finance*) show that non-routine insider purchases earn positive abnormal returns.
- **Fractional Kelly under uncertainty:** MacLean et al. (2010) and Baker and McHale (2013) show that full Kelly sizing causes severe drawdowns under estimation error.

## What failed under strict backtesting

We tested four biotech rules causally net of spreads, fees, and UK tax (one trial each, no parameter search). All four failed:

- **Retinal relative momentum (`retinal-biotech-relative-momentum`):** Rejected. Ranking `KOD`, `REGN`, `EYPT`, and `OCUL` on 126-day return over `XBI` earned a +0.22 net Sharpe ratio against +0.61 for buy-and-hold (2006–2026). Maximum drawdown reached −87.2% with a 2.32 lower tail exponent. Monthly momentum chases clinical rallies straight into overnight Phase 3 reversals.
- **Post-jump pullback proxy (`biotech-post-jump-stabilization`):** Rejected. Across 13 biopharma stocks (1962–2026), buying 10-day dips after 63-day surges earned a −0.07 net Sharpe ratio (DSR 0.30, null $p = 0.996$). Without exact Form 424B5 offering dates and ClinicalTrials.gov calendars (#3804), a price proxy catches exhaustion rather than temporary supply.
- **Weekly options IV-spread timing (`kod-options-iv-spread`, `xbi-options-iv-spread`):** Rejected. On 2018–2026 Alpha Vantage option chains, `KOD` earned a −0.02 net Sharpe ratio (vs. +0.91 buy-and-hold), and `XBI` earned −0.92 (vs. +0.18). Stepping into cash during volatility backwardation misses the sharpest biotech turnaround rallies.
- **Jump-trimmed `XBI` beta hedging:** Excluding jump days above four standard deviations from 126-day `XBI` regressions lifted `KOD` hedged return by 3.3 points over OLS (+28.6% vs. +25.3%). Yet clinical drawdowns stayed above 95% on all three small-cap peers (`KOD` −97.0%, `OCUL` −95.9%, `EYPT` −100.0%). Sector beta hedging does not hedge binary biology.

## What actually worked

Two mechanisms delivered measurable improvements:

1. **Following 10% specialist owners (`biotech-ten-pct-owner-buyers`):** Inspired by Baker Bros.' stake in `KOD`, we tested weekly Form 4 signals across 13 biopharma stocks (2006–2026, 5,144 days). Generic executive net buying (`biotech-insider-net-buyers`) failed ($p = 0.346$). Holding stocks with 10%-owner Form 4 filings and open-market buys (inverse-63d-vol weighted, 33% cap) qualified as a **shared-pool `candidate`**. It earned +617.8% net (+10.1% a year, Sharpe +0.48) at 32.1% exposure (+32.5% capital efficiency). Its DSR reached 0.99, at the 100.0th percentile vs. exposure-matched buy-and-hold ($p = 0.001$).
2. **Controlling size instead of hedging sector beta:** Over 2019–2026 (1,999 days), inverse-63d-volatility weights cut the four-stock retinal drawdown from −71.4% to −54.2%. That raised Sharpe from 0.70 to 0.79 (+27.9% a year). A 5%-capped quarter-Kelly satellite around an `XBI` core lifted annualised return from +9.1% to +13.8% and Sharpe from 0.43 to 0.55. Volatility stayed nearly flat (33.5% vs. 32.9%) and drawdown dipped (−63.4% vs. −63.9%).

## Takeaway heading into 2027

At USD 8 billion ahead of Zenkuda's BLA review and `KSI-101`'s Q2 2027 pooled readout, `KOD` is no longer a distressed binary call option. Markets now value it as a commercial retinal franchise competing with Regeneron's Eylea HD and Roche's Vabysmo. For systematic biotech trading, four rules follow from our tests:

- Do not chase plain price momentum into unhedged Phase 3 risk.
- Do not rely on `XBI` beta hedges to cap clinical drawdowns.
- Track 10% specialist Form 4 sponsors rather than broad executive trades.
- Use inverse-volatility weights and hard fractional-Kelly caps for risk control.

All data pipelines, backtest records, and the full empirical study sit in this repository under PRs #3800, #3805, #3806, #3807, and #3809.
