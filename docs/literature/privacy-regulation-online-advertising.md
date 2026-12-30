# Privacy Regulation and Online Advertising

**Citation.** Avi Goldfarb (Rotman School of Management, University of Toronto) and Catherine E. Tucker (MIT Sloan School of Management), "Privacy Regulation and Online Advertising," *Management Science*, vol. 57, no. 1, January 2011, pp. 57–71 (<https://doi.org/10.1287/mnsc.1100.1246>). No private funding disclosure affects the empirical design.

**Status.** **used** — quantifies how privacy rules impair behavioral ad targeting on general-interest platforms. It explains regulatory and platform-privacy revenue shocks in `docs/tickers/META.md`.

**Read.** Read on 2026-12-30 from the published abstract and verified academic summaries. The full journal text, econometric robustness tables, and survey appendices did not come back verbatim. Only verified sample sizes and headline estimates appear below.

## Summary

**Claim.** Privacy rules that restrict behavioral tracking cut measured online display ad effectiveness by roughly 65% on average. The steepest losses occur on general-interest websites and smaller, less obtrusive ad formats.

**Method.** The authors analyze 3.3 million survey responses from users randomly exposed to 9,596 online display advertising campaigns across European Union and non-EU countries. They apply a triple-differences design comparing exposed versus control users, before versus after the 2003–2004 EU ePrivacy Directive implementation, across EU versus non-EU jurisdictions. The study measures stated purchase intent and ad recall as outcome variables.

**Findings, as the source reports them.**

| Finding | Setting | Value |
| --- | --- | --- |
| Survey responses | Randomized ad-exposure field data | 3.3 million users |
| Advertising campaigns | Multi-country online display ads | 9,596 campaigns |
| Policy shock | EU ePrivacy Directive rollout | 2003–2004 |
| Drop in ad effectiveness | EU vs non-EU stated purchase intent | ~65% relative decline |
| Heterogeneity by site type | General content vs specialized content | Larger drop on general-interest sites |
| Heterogeneity by ad format | Plain banners vs rich/obtrusive media | Smaller drop for rich, obtrusive formats |

## Where the claims go beyond the evidence

- **Stated purchase intent rather than realized revenue.** The survey measures stated purchase intent and recall, not verified clicks, conversions, or advertiser return on ad spend.
- **Pre-mobile, pre-social-feed ad ecosystem.** The 2003–2004 data cover desktop banner display ads rather than mobile in-feed video, first-party logged-in social graphs, or AI-driven ranking models.
- **First-party scale advantages.** Later privacy rules such as GDPR and Apple's App Tracking Transparency hurt third-party ad networks hardest. Closed logged-in ecosystems recover faster by rebuilding conversion modeling with first-party data.
- **No equity-market test.** The study estimates advertising efficacy, not stock-return predictability or regulatory event alpha.

## Use in this repo

- **Mechanism for regulatory and platform shocks in `META`.** `docs/tickers/META.md` uses Goldfarb and Tucker (2011) alongside [Platform Competition in Two-Sided Markets](platform-competition-two-sided-markets.md). Privacy shocks such as Apple's 2021 ATT rollout and regulatory settlements trigger sharp revenue and multiple drawdowns. Rich video formats (Reels) and first-party AI targeting mitigate that damage over time.
- **No direct privacy-regulation series.** Our store does not carry a structured regulatory-enforcement index, so the paper informs fundamental risk framing and volatility-regime management rather than a standalone signal.
