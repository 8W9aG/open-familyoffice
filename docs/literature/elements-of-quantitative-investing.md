# The Elements of Quantitative Investing

**Citation.** Giuseppe A. Paleologo. *The Elements of Quantitative Investing*. Wiley Finance series, John Wiley & Sons, 2025. ISBN 978-1-394-26545-9 (print), 978-1-394-26547-3 (ePDF). The book states no edition. The book names no employer. It says it grew from the author's course notes at Cornell (ORIE 5256) and NYU (MATH-GA 2708). The issue that asked for this review lists industry roles at Balyasny, Citadel, Millennium and HRT. The book does not state them. It gives no funding or tool disclosure.

**Status.** **Planned.** #614 builds the first portfolios, and #639 reviews Grossman and Zhou's drawdown rule. This book gives a practitioner's method for both. Two follow-up issues take its other ideas: #730 for the Rademacher Anti-Serum, and #731 for post-trade attribution. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from a PDF of the book, 493 pages, that the maintainer supplied and owns a copy of. I extracted the text with `pdftotext`. Four subagents read all 15 chapters, the front matter and the reference list. The extraction lost nearly every equation in its own line, and the figures. So I checked the formulas that this page gives against the PDF's page images: (8.5), (8.6), (12.6), (12.7), (13.13) and Theorem 14.1. I also checked Tables 8.5 and 8.6. The other formulas below come from the text's own words, and say so. The copy is not in the repo.

## Summary

**Claim.** Quantitative investing is one process: model returns, test forecasts, build the portfolio, then attribute the result. Each step needs simple, legible methods that take estimation error into account from the start.

**Method.** A graduate textbook, with derivations in the appendices. It has few tests on data. Its data is mostly US equities, often with a commercial risk model (Axioma) as an input.

- **Returns and risk (Chapters 2, 4–7).** EWMA volatility, which equals GARCH(1,1) with no constant term. Factor models, fundamental (a weighted cross-sectional regression each period) and statistical (PCA with shrunk eigenvalues). The book judges risk models by QLIKE, a minimum-variance test and a Mahalanobis test, not by R².
- **Backtests (Chapter 8).** Best practices: point-in-time data, no leakage, pre-registered theories, one codebase for backtest and production. A critique of cross-validation and walk-forward. Then the **Rademacher Anti-Serum (RAS)**: a lower bound on the Sharpe ratio of every one of N strategies at once. It needs only their T×N matrix of walk-forward returns. With R̂ the matrix's Rademacher complexity, a strategy is "Rademacher positive" when θ̂ − 2R̂ > 0 (8.6). It is "positive" when also θ̂ − 2R̂ − 2√(log(2/δ)/T) > 0 (8.5).
- **Portfolios (Chapters 9–11).** Mean-variance optimisation (MVO), with weights ∝ Ω⁻¹α. Factor-mimicking portfolios. The fundamental law of active management. Constraints treated as penalties, which regularise against estimation error. Market impact models, and multi-period trading toward a target.
- **After the trade (Chapters 12–14).** Beta hedges shrunk for the error in the beta. Kelly sizing, fractional Kelly and the Grossman–Zhou drawdown rule. Performance attribution with standard errors, and the information ratio split into selection, diversification and sizing.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Cross-validation picks the best of N=500 useless features, T=1,250 days, 1,000 datasets (Table 8.1) | share that pass at 1% | 19% |
| The same, N=2, T=5,000 | share that pass at 1% | 1.2% |
| RAS on simulated strategies with no edge, N up to 5,000, T up to 5,000 (Tables 8.3–8.4) | share called positive, either rule | 0.0% |
| RAS, 20% of strategies with an edge, T=2,500, ρ=0.2 | share found by the full bound (8.5) | 1.7% (N=500), 0.1% (N=5,000) |
| The same | share found by the Rademacher rule (8.6) | 19.9–20.0%, no false discovery |
| Jensen, Kelly and Pedersen factors, US, N=153, T=13,155 days (Table 8.5) | Rademacher positive / full bound | 18.3% / 0% |
| The same, 16 other countries | Rademacher positive | 6.5% (HKG), 0.7% (GBR, MYS), 0 elsewhere |
| Chen and Zimmerman anomalies, N=192, T=5,911 (Table 8.6) | Rademacher positive / full bound | 3.1% / 0% |
| Russell 3000, one-year window to 2008-07-01 (Figure 7.6) | PCA factors for 50% of variance: raw, scaled by total vol, by idio vol | 30, 20, 10 |
| Grossman–Zhou against fractional Kelly, simulated daily mean 0.08%, vol 1%, 25,200 days, 30% drawdown limit | mean daily return | about 0.09% against 0.075% |
| A strategy with vol 19% and an estimated Sharpe ratio of 0.84 | full Kelly leverage | 4.4, "and go bankrupt" |

The author says of RAS: "The bounds are too conservative." He recommends the Rademacher rule, with constants tuned by simulation.

**Rules precise enough to code.** I checked these against the page images.

- **The Grossman–Zhou rule (13.13).** With high watermark Mₜ, drawdown dₜ = 1 − Wₜ/Mₜ and largest allowed drawdown D, hold the fraction fₜ = (μ/σ²)(1 − (1 − D)/(1 − dₜ)). At the high watermark this is D times the Kelly fraction. It falls to zero at the limit.
- **The shrunk hedge (12.6–12.7).** With estimated betas β̂, their error covariance Ω_η and the book w, the shrinkage factor is y = 1 − w′Ω_ηw/(w′β̂)². Buy −max(y, 0) × β̂′w of the hedge. If the betas carry no edge, y is 0 in expectation, so the rule does not hedge.
- **Selection and sizing (Theorem 14.1).** The empirical information ratio is the mean over periods of selection × diversification + sizing. Selection is the mean of sign(wᵢ)zᵢ, with zᵢ the idiosyncratic return over its volatility. Diversification is ‖v‖₁/‖v‖₂ over dollar volatilities vᵢ. Sizing is the covariance of position size with selection. (The three definitions are from the text's words.)
- **Combine strategies by their Sharpe ratios (Insight 9.2).** Dollar volatility per strategy ∝ C⁻¹s, with s the strategies' Sharpe ratios and C their correlation matrix. (From the text's words.)

## Where the claims go beyond the evidence

**The book asserts most of its practice, and does not test it.** The author says the best practices of §8.1 come "by experimentation", not from theory. The book does not test its half-lives: 3 months to 2 years for factor variances, and 10–20 days for the short-term update. Nor does it test the winsorisation threshold of 5–10, or the 1–2-day buffer between folds.

**The RAS evidence is narrow.** The simulations are iid, with equal correlation between strategies and one edge size. RAS assumes iid rows, and its time-dependent form is only asymptotic. The book's remedy for autocorrelation is to average non-overlapping blocks. That is untested.

**The source is inconsistent on two RAS details.** §8.4.1 first gives the simulated Sharpe ratio as 0.1, then as 0.2. The "Error" column of Tables 8.5 and 8.6 equals 2√(2 log(2/δ)/T) at δ = 0.05, for example 0.047 at T = 13,155. That is √2 times the term in (8.5). The book does not say why. (The second point is my arithmetic.)

**The anomaly tests miss the unpublished trials.** The author says so: the variants tested before publication are not in the data, so the true R̂ would be higher.

**Chapters 9–14 show almost nothing on data.** They are derivations and illustrations. No strategy, return, turnover, cost or capacity number comes from a backtest. The impact models get no calibration.

**The overfitting literature is only partly engaged.** The deflated Sharpe ratio, PBO and MinBTL of Bailey and López de Prado are not cited anywhere. Harvey and Liu are in the bibliography but not in Chapter 8. So the book never compares RAS with the corrections in common use.

## Use in this repo

**The decision rule already does more than Chapter 8 asks.** `verdict.py` (PROTOCOL_VERSION 2) needs a deflated Sharpe ratio of at least 0.95, then StepM on the alpha at a 10% family-wise error rate. It also charges costs and tax, and plants a look-ahead oracle. The book agrees on pre-registration, point-in-time data and a full record of trials (the ledger, #7). Its only guard on folds is a fixed 1–2-day buffer. `splits.py` purges by each label's horizon and embargoes after each test block, and #31 measures what those guards are worth.

**RAS handles correlated trials without an effective N.** The repo estimates an effective number of trials for the deflated Sharpe ratio. RAS needs only the T×N matrix of trial returns, which the ledger already holds. Its full bound found almost nothing in the book's own tests, so it should not gate a verdict. #730 adds it as a reported check beside PBO, and compares it with DSR on the same trials. A change to the rule itself would need the maintainer and a PROTOCOL_VERSION bump.

**For #614: combine strategies, not signals.** §9.6 shows the two give the same portfolio when costs are small and all managers use MVO. That supports `portfolios.py`, which combines whole strategies and nets their trades. C⁻¹s is the correlation-aware rule, but Chapter 10 warns that raw it loses 10–50% of the Sharpe ratio to estimation error. So a #614 candidate should shrink C toward the identity and the Sharpe ratios toward their mean. With equal Sharpe ratios it is a correlation-adjusted risk parity, which contrasts with the inverse volatility that `portfolios.py` already has.

**For #614 and #639: the drawdown rule is simple to code.** (13.13) needs only the high watermark and two Kelly inputs. The book's simulation favours it over fractional Kelly on drawdown, but ignores costs and the sudden selling at the limit. The author calls it "a useful heuristic … as an overlay". `kelly-parameter-uncertainty.md` already argues that an estimated Kelly fraction must shrink, and Chapter 13 proves the same by Jensen's inequality.

**Post-trade attribution fits paper trading.** A strategy in paper trade (P1) has daily positions and returns. Chapter 14 splits its PnL into trading and position PnL, then into factor and idiosyncratic PnL, each with a standard error. Theorem 14.1 then says whether its sizing adds to its information ratio or takes from it. #731 builds this into the tearsheet, with the market and the Fama–French factors as the model.

**A full fundamental risk model is out of reach for now.** Chapter 6 needs point-in-time industries, constituents and delisted returns, which the registered free sources lack. The cheap route is a time-series model on the Kenneth French factors, which `betas.regression` already fits. Chapter 5's tests, QLIKE and the minimum-variance test, are how to judge such a model. R² is not.

**The shrunk hedge applies to a strategy's market exposure.** A strategy hedged with SPY at its estimated beta can end up riskier than unhedged, when the beta's error is large against the beta. Rule (12.6) sizes the hedge from the beta's standard error, which `betas.beta` already reports. No open issue hedges a strategy yet, so this stays a note.
