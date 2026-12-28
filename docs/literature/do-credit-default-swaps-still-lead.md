# Do Credit Default Swaps Still Lead?

**Citation.** Salil Gadgil (Office of Financial Research, U.S. Department of the Treasury). "Do Credit Default Swaps Still Lead? The Effects of Regulation on Price Discovery." Office of Financial Research Working Paper 24-04, 17 July 2024 ([PDF](https://www.financialresearch.gov/working-papers/files/OFRwp-24-04_do-credit-default-swaps-still-lead-the-effects-of-regulation-on-price-discovery.pdf), [landing page](https://www.financialresearch.gov/working-papers/2024/07/17/do-credit-default-swaps-still-lead/)). Preprint, no journal venue given. The author is staff at the Office of Financial Research and includes the standard Treasury disclaimer. No code or replication package is available. The data combine confidential supervisory DTCC records, vendor feeds (Markit, Mergent FISD, TRACE), and public FRED and DTCC Top 1000 files. Cover page, title page and landing page all match on date and number.

**Status.** **Used.** `papers/cdx-lead-credit-funds/` cites Table 7 for the daily lead of CDX indices over ICE's bond indices. Both citations in that paper match this text. The review adds a note to #4607 on the CDX–ICE spread gap.

**Read.** Read on 2026-12-28 by an AI subagent from the 44-page PDF. The subagent extracted all 44 pages with `pdftotext -layout`, covering Sections 1 to 5, Tables 1 to 7, Figures 1 to 7 captions, and Appendix A. It checked Tables 3 to 7 as page images, including Table 7 at high resolution, and verified the OFR landing page. It did not inspect Figures 1 to 7 as images.

## Summary

**Claim.** Post-crisis rules, especially the September 2016 Uncleared Margin Rules (UMR), weakened price discovery in single-name credit default swaps (CDS). Index CDS (CDX) are mostly centrally cleared and diversified. Informed traders shifted into them, so their daily lead over corporate bond indices did not change.

**Method.**

- **Sample.** January 2011 to December 2019, leaving out the 2008 crisis and COVID-19. Lead-lag tests split the sample into Pre-UMR (January 2011 to August 2016) and Post-UMR (September 2016 to December 2019). Rating tests also report Pre-Rule (2011 to 2013) and Rule Implementation (2014 to 2019).
- **Data.** End-of-day composite quotes for five-year North American senior unsecured CDS and for CDXNAIG and CDXNAHY come from Markit. Single-name corporate bond yields come from TRACE (cleaned per Dick-Nielsen, 2014) and Mergent FISD, turned into volume-weighted daily spreads over Treasuries. Index bond spreads are the ICE BoA US Corporate Index and High Yield Index from FRED. Clearing and volume splits use supervisory DTCC records and the public DTCC Top 1000 list.
- **Rating event study (Tables 1–2).** Abnormal percentage CDS spread changes around S&P rating decreases, using a market model against CDXNAIG or CDXNAHY over days $[-200, -91]$. The Pre-Event Ratio divides the cumulative abnormal move on $[-90, -2]$ by that on $[-90, 1]$, with delta-method standard errors.
- **Lead-lag panel VAR (Tables 3–7).** Two-lag panel vector autoregression of daily percentage spread changes with entity fixed effects and no contemporaneous term. The author winsorizes all spread changes at 0.3% and 99.7%. Standard errors cluster by date. Cross-sectional tests split single names by pre-UMR volume, central clearing propensity, and 12-month correlation with CDX. The paper uses no Hasbrouck Information Share, Component Share, VECM, or trading strategy baseline.

**Findings, as the source reports them.** Numbers are coefficients on daily percentage spread changes, with standard errors in parentheses (`*` 10%, `**` 5%, `***` 1%).

| Setting | Pre-UMR / Pre-Rule | Post-UMR | Difference / DiD |
| --- | --- | --- | --- |
| Rating Pre-Event Ratio, all entities ($N=449$) | 0.9038*** (0.0316) | 0.7765*** (0.0373) | −0.1273*** (0.0489) |
| Single-name $\Delta\text{CDS L1} \to \Delta\text{Bond}$ ($N=541{,}095$ / $331{,}721$) | 0.2014*** (0.018) | 0.1089*** (0.0291) | — |
| Single-name $\Delta\text{Bond L1} \to \Delta\text{Bond}$ | −0.1447*** (0.0042) | −0.0967*** (0.0045) | — |
| High-volume single-name $\Delta\text{CDS L1} \to \Delta\text{Bond}$ ($N=346{,}346$ / $212{,}777$) | 0.2427*** (0.0216) | 0.1118*** (0.0367) | DiD vs low: 0.1394** (0.0684) |
| Low-volume single-name $\Delta\text{CDS L1} \to \Delta\text{Bond}$ ($N=112{,}581$ / $81{,}790$) | 0.0935*** (0.0333) | 0.102** (0.0419) | — |
| Non-clearable high-volume $\Delta\text{CDS L1} \to \Delta\text{Bond}$ | 0.2136*** (0.034) | 0.0409 (0.0454) | 0.1727*** (0.0567) |
| Low-clearing-propensity high-volume $\Delta\text{CDS L1} \to \Delta\text{Bond}$ | 0.2852*** (0.0249) | 0.1534*** (0.0414) | 0.1318*** (0.0483) |
| High-clearing-propensity high-volume $\Delta\text{CDS L1} \to \Delta\text{Bond}$ | 0.2189*** (0.0276) | 0.1036* (0.0544) | 0.1154* (0.0611) |
| Triple interaction $\Delta\text{CDS L1} \times \text{Post-UMR} \times \rho^{\text{CDX}}$ ($N=780{,}862$) | — | — | −0.25** (0.11) |

**Table 7: CDX indices against ICE BoA bond indices.** The regression pools CDXNAIG with ICE BoA US Corporate and CDXNAHY with ICE BoA High Yield. Pre-UMR has 2,558 observations (about 1,279 days per pair) and Post-UMR has 1,600 (about 800 days per pair).

| Lagged predictor | Pre-UMR $\Delta$ CDS | Pre-UMR $\Delta$ Bond | Post-UMR $\Delta$ CDS | Post-UMR $\Delta$ Bond |
| --- | --- | --- | --- | --- |
| $\Delta$ CDS Spread L1 | 0.059* (0.0332) | 0.1821*** (0.0169) | 0.0187 (0.0414) | 0.1979*** (0.025) |
| $\Delta$ Bond Spread L1 | 0.0449 (0.0566) | 0.0213 (0.0355) | −0.0326 (0.044) | −0.0217 (0.0415) |
| $\Delta$ CDS Spread L2 | −0.0139 (0.0317) | 0.047*** (0.0154) | −0.0014 (0.0422) | 0.0754*** (0.0226) |
| $\Delta$ Bond Spread L2 | −0.0141 (0.0506) | 0.0454 (0.0332) | 0.0296 (0.0431) | 0.105** (0.0408) |

The author reports that the first-lag CDX lead (`0.1821` Pre-UMR, `0.1979` Post-UMR) does not differ significantly across periods. Bond indices do not lead CDX in either period. By December 2019, about 70% of index CDS gross notional is centrally cleared, against about 30% for single-name CDS.

## Where the claims go beyond the evidence

**Stale bond prices and closing times are never tested.** The words "stale" and "non-synchronous" never appear in the paper. ICE's bond indices aggregate evaluated quotes on bonds that often do not trade that day. A one-day lead of Markit's CDX quote over FRED's ICE bond index can come from stale evaluated prices or different cut-off times. It need not reflect faster price discovery. Table 3 shows strong negative one-day autocorrelation in TRACE single-name bond spread changes (`−0.1447***` Pre-UMR, `−0.0967***` Post-UMR), consistent with bid-ask bounce in real trades. Table 7 shows no such bounce in ICE's bond indices (`0.0213` and `−0.0217`), which fits smoothed evaluated quotes.

**Table 7 pools IG and HY, omits the contemporaneous move, and prints no difference test.** Pooling the two indices hides whether high yield behaves like investment grade. Dropping day-$t$ co-movement from the PVAR leaves out how much information arrives on the same day. The text says the Pre-UMR and Post-UMR first-lag estimates (`0.1821` and `0.1979`) are not significantly different, but prints neither the test statistic nor the p-value.

**The CDS side uses indicative quotes, not trades.** Markit composite spreads come from dealer quotes rather than executed prices. The paper does not check whether dealer quote updates lag or smooth differently after UMR.

**Internal contradiction on High-Propensity clearing.** Section 1 (p. 5) states that the Pre-to-Post drop for High-Propensity clearable entities fails to reach significance at the 10% level. Section 4.4 (p. 26) and Table 5 (p. 28) both report `0.1154* (0.0611)`, which is significant at 10%.

**No multiple-testing correction and missing counts.** Across Tables 1 to 7, dozens of coefficients carry unadjusted stars. The paper never reports the exact count of unique reference entities, bond CUSIPs, or trading days, and releases no code or public replication data.

**Credit.** The author explicitly states that the rating event study is not causal and that UMR affects all firms, leaving no clean control group. He also notes that Markit quotes stand in for regulatory transaction data and that welfare effects lie outside the paper.

## Use in this repo

**Citations in `papers/cdx-lead-credit-funds/` hold.** That paper (#4598) cites Gadgil (2024) twice. It cites the pooled daily lead of CDX over ICE's bond indices before and after September 2016. It also contrasts a bond index with exchange-traded bond funds (`HYG`, `JNK`). Both statements match Table 7 and Section 4.5, so the published paper needs no addendum.

**How much of Table 7 comes from stale ICE bond prices is unknown.** Gadgil (2024) does not measure or control for stale bond quotes, non-synchronous trading, or closing-time offsets. Our study in `papers/cdx-lead-credit-funds/` finds no hourly lead of `CDX.NA.HY` over `HYG` (`0.04` bp, 95% interval `−0.78` to `0.86` bp) or `JNK` (`0.18` bp, `−0.73` to `1.08` bp) after a 15-minute wait. Those tests rule out a tradable hourly lead with 0.96 and 0.90 power. That contrast suggests stale bond pricing in ICE's indices may drive Table 7's `0.1821` to `0.1979` daily coefficient. Our daily ETF tests lack power (`0.01`) to settle the daily horizon.

**No direct support for a CDX–ICE spread gap signal (#4607).** Gadgil (2024) never studies the CDS–bond basis, the spread gap between CDX and ICE's indices, or any trading rule. Table 7's one-day (`0.1821` / `0.1979`) and two-day (`0.047` / `0.0754`) catch-up of ICE's bond index is a caution for #4607, not an endorsement. A gap between `CDX-HY-5Y` (`registry/datasets/dtcc-swaps.yaml`) and `BAMLH0A0HYM2` can reflect stale evaluated quotes in ICE's index rather than mispricing in `HYG` or `JNK`. In addition, `open_familyoffice/storage/late_posts.py` records that FRED posts `BAMLH0A0HYM2` and `BAMLC0A0CM` one business day late, whereas DTCC's file arrives around 00:15 UTC the next day. Any test on #4607 must respect both timestamps and check power first. We posted a note on #4607 with these points.

**No qualitative rule to test.** The paper studies regulatory microstructure and offers no discretionary judgement or forecast to turn into a checklist or scored probability.
