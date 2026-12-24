# Financial Machine Learning

**Citation.** Bryan T. Kelly (Yale School of Management, AQR Capital Management and NBER) and Dacheng Xiu (University of Chicago Booth School of Business). "Financial Machine Learning". *Foundations and Trends in Finance* 13(3–4), 2023, pp. 205–363. DOI [10.1561/0500000064](https://doi.org/10.1561/0500000064). Open working paper: [NBER Working Paper 31502](https://www.nber.org/papers/w31502), July 2023, DOI [10.3386/w31502](https://doi.org/10.3386/w31502). The working paper carries an AQR Capital Management disclaimer and an NBER working-paper disclaimer. The survey releases no code of its own. Section 3.1 cites public factor datasets at `jkpfactors.com`, `openassetpricing.com` and Welch and Goyal's data page.

**Status.** **Planned.** The survey maps ML return prediction, latent factor models, text and image signals, and cost-aware portfolio choice onto our strategy work (#425, #614, #417–#420). Follow-up issues #1012 and #1013 review its two most actionable primary papers for this repo. No code in the repo uses this survey directly yet.

**Read.** Read on 2026-12-01 from the official NBER Working Paper 31502 PDF (160 pages). Chapters 1–6 span PDF pages 1–137. Three research subagents read every line of extracted text (`pypdf`) across Chapters 1–6 verbatim. We did not read the paywalled *Foundations and Trends in Finance* print edition, so its wording or pagination may differ slightly. Text extraction omitted curves and diagrams in Figures 2.1–2.2, 3.1–3.10, 4.1–4.4 and 5.1–5.2, so no number below comes from a plotted curve. Nobody read the reference list (pages 138–160).

## Summary

**Claim.** Asset prices are conditional expectations over large information sets with unknown functional forms. Machine learning combines flexible nonlinear models, regularization and fast optimization to improve return forecasts, latent factor pricing and portfolio choice. Because markets are noisy and finite samples limit learning, prudent shrinkage and economic structure matter more than classical parsimony.

**Method.**

- **Virtue of complexity (Ch. 2).** Summarizes random-matrix asymptotics from Kelly, Malamud and Zhou (2022a) and Didisheim et al. (2023) as complexity c = P / T grows. Under ridge shrinkage, expected out-of-sample R² and Sharpe ratios rise monotonically. A "complexity wedge" separates in-sample fit from feasible out-of-sample gains.
- **Return prediction and experimental design (Ch. 3.1–3.9).** Surveys pooled panel models on CRSP–Compustat monthly stocks, corporate bonds, Treasuries and high-frequency equities. Recommends temporally ordered train–validation–test splits with an embargo between training and validation, plus rolling windows under regime shifts. Compares OLS, elastic net, GAM group lasso, PCR, PLS, Scaled and Supervised PCA and PPA. Also covers GBRT, random forests, AP-Trees, P-Trees, feed-forward networks and RNN/LSTM models.
- **Alternative data: text and images (Ch. 3.10).** Traces text models from Loughran–McDonald dictionaries and supervised bag-of-words topic models (SESTM, Ke et al., 2019) to pre-trained LLM embeddings. Evaluates BERT, GPT and OPT embeddings on news (Jiang, Kelly and Xiu, 2023). Surveys CNNs on daily OHLCV price charts (Jiang, Kelly and Xiu, 2022/2023) and news photos.
- **Risk–return tradeoffs and alphas (Ch. 4).** Reviews APT latent factor models: PCA, Giglio–Xiu three-pass risk premia, matrix completion, RP-PCA and supervised PCA. Covers double-ML factor selection (Feng et al., 2020), conditional IPCA (Kelly et al., 2020b), conditional autoencoders (Gu et al., 2020a) and high-frequency semimartingale PCA. Closes with feasible versus infeasible APT Sharpe bounds (Da et al., 2022) and FDR versus Bayesian hierarchical multiple testing.
- **Optimal portfolios, SDFs and costs (Ch. 5).** Shows sample plug-in Markowitz weights are inadmissible (Kan and Zhou, 2007). Replaces plug-in estimation with integrated utility optimization via Maximum Sharpe Ratio Regression (MSRR), ridge MSRR and neural MSRR. Covers SDF estimation (Kozak et al., 2020, Chen et al., 2021 GAN, and Chen and Ludvigson, 2009 nonlinear habit) and Hansen–Jagannathan distance. Embeds quadratic trading costs via one-step aim-portfolio learning (Jensen et al., 2022) and limits reinforcement learning to large price-impact traders.

**Findings, as the source reports them.** Every number comes verbatim from NBER WP 31502 text or tables.

| Setting | Metric | Value |
| --- | --- | --- |
| Lewellen (2015), 15 linear signals, US stocks (Table 3.2) | monthly H−L return, annual SR (EW / VW) | 2.49%, SR 1.72 / 1.55%, SR 0.82 |
| Gu et al. (2020b), 920 features, 1987–2016 (Tables 3.3–3.5) | monthly OOS R² (all / top 1,000, NN3) | 0.40% / 0.70% (OLS+H −3.46% / −11.28%) |
| The same, NN4 decile H−L spread (Table 3.5) | monthly mean, FF5+Mom alpha, IR (VW / EW) | 2.26%, 1.76%, IR 1.18 / 3.33%, 3.08%, IR 2.40 |
| The same, linear ML EW decile spreads (Sec. 3.4–3.5) | annual OOS Sharpe (ENet / PLS / PCA) | 1.33 / 1.47 / 1.89 |
| Avramov et al. (2022b), Compustat FDI lasso (Sec. 3.4) | VW decile annual OOS IR vs. FFC4 | 0.8 |
| Kelly & Pruitt (2013), cross-sectional PLS (Sec. 3.5.1) | annual market OOS R² | 13% (SR up by more than a third) |
| Rossi (2018), GBRT macro market timing (Sec. 3.6) | monthly OOS R², directional accuracy | 0.3% (vs. −0.7% mean), 57.3% |
| Moritz & Zimmermann (2016), 200-tree RF (Sec. 3.6) | monthly EW decile spread | 2.3% (driven by 1-month reversal) |
| Bali et al. (2020), 43 US corporate bond signals (Table 3.6) | monthly OOS R², VW spread (FFN / LSTM / OLS) | 2.37%, 0.75% / 2.28%, 0.79% / −3.36%, 0.16% |
| Jiang, Kelly & Xiu (2022), daily OHLCV CNN, 1993–2019 (Sec. 3.10.2) | weekly H−L decile annual OOS SR (EW / VW) | 7.2 / 1.7 |
| Giglio & Xiu (2021), 647 portfolios, 3-pass (Table 4.1) | placebo factors significant (2-pass FF3 / 3-pass) | 3 of 4 / 0 of 4 |
| Feng, Giglio & Xiu (2020), double-ML from 1994 (Sec. 4.2.4) | useful factors out of 120+ candidates | 17 |
| Kelly, Pruitt & Su (2020b), 11,452 stocks, 599 months (Table 4.2) | IPCA5 vs. FF5 stock pred. R² (in-sample) | 0.70% (3,180 params) vs. 0.29% (57,260) |
| The same, 37 managed portfolios (Fig. 4.2 text) | significant alphas (FFC6 / IPCA5) | 29 of 37 / 4 of 37 |
| Da, Nagel & Xiu (2022), 27 factors, 1975–2020 (Sec. 4.6.1) | infeasible vs. feasible ML annual SR | > 2.5 vs. < 0.5 (before costs) |
| Simon et al. (2022), 3-layer NN MSRR (Sec. 5.4) | annual OOS Sharpe (linear / NN) | 1.8 / 2.5 (+40%) |
| Didisheim et al. (2023), random-feature ridge MSRR (Sec. 5.4) | annual OOS Sharpe at 30,000 parameters | flattens near 4 |
| Kozak, Nagel & Santosh (2020), ridge SDF (Sec. 5.5) | annual IR vs. CAPM (50 / 1,375 signals) | 0.65 / 1.32 |

## Where the claims go beyond the evidence

**No transaction costs, turnover or drawdowns in almost every headline result.** Nearly all reported Sharpe ratios are gross before fees, spreads, short-sale borrow costs and market impact. Section 5.6 admits that cost-agnostic ML strategies often lose money net of costs because signals concentrate in small, illiquid stocks. Yet Section 5.6.1 reports zero numerical net-of-cost Sharpe ratios, turnover figures or AUM limits for Jensen et al. (2022).

**LLM pre-training look-ahead bias goes unmentioned.** Section 3.10.1 praises pre-trained BERT, GPT and OPT embeddings for delegating text representation to models trained on vast corpora. It never warns that pre-training data cover the backtest years and can leak future outcomes (`gpt-sentiment-lookahead.md`). Section 3.10.1 also prints no Sharpe ratios, sample dates or rebalancing rules for SESTM or LLM embeddings.

**Zero-benchmark OOS R² and unchallenged complexity claims.** Table 3.4 benchmarks monthly stock R² against zero rather than the prevailing historical mean. Chapter 2 presents Kelly, Malamud and Zhou's virtue-of-complexity theory without Nagel's (2025) later critique (`virtue-of-complexity.md`). Nagel shows that T = 12 random-feature market timing reduces to mechanical volatility-timed momentum.

**Heavy author self-citation and missing cross-asset coverage.** The survey draws heavily on the authors' own papers (GKX, KMZ, IPCA, SESTM, CNN trends, three-pass PCA, Didisheim et al. and Jensen et al.). It omits equity options and crypto from Section 3.8 prediction tables. It also prints no empirical numbers for Chen et al.'s (2021) GAN SDF or Gu et al.'s (2020a) conditional autoencoder.

**Small inconsistencies in WP 31502.** Section 3.4 describes Gu et al.'s (2020b) feature set as about 1,000 variables (~100 characteristics × 10 macro predictors). Section 3.7 instead states 920 features (94 × 8 + 74 industries). Page 84 refers to "the last two columns of Table 4.1", though Table 4.1 has three numeric columns. Equation (5.13) writes min over w while minimizing over β, and page 122 calls the adversarial max over g an "inner minimization".

**Credit.** The authors clearly state the small-sample, low-SNR and non-stationarity limits of financial data. They highlight Da, Nagel and Xiu's (2022) result that feasible ML Sharpe ratios fall below 0.5 before costs even when infeasible APT Sharpe exceeds 2.5. They also caution that cost-agnostic ML picks high-friction anomalies and that RL adds little for price-taking investors.

## Use in this repo

**What this survey adds beyond Nagel (2021) and Gu, Kelly and Xiu (2020).** Nagel (`machine-learning-in-asset-pricing.md`, #157) focuses on Bayesian priors, shrinkage and SDF regularization on US stocks. Gu, Kelly and Xiu (`empirical-asset-pricing-ml.md`, #423) compare 13 tabular models on one CRSP panel. This survey adds five topics neither covers:

1. Text, pre-trained LLM embeddings and OHLCV image CNNs (Sec. 3.10).
2. Cross-asset bond prediction and international transfer learning (Sec. 3.8).
3. Latent factor inference from three-pass PCA to IPCA and feasible APT bounds (Ch. 4).
4. Integrated MSRR and random-feature SDFs (Ch. 5.1–5.5).
5. One-step cost-aware dynamic portfolio optimization and an RL price-impact boundary (Ch. 5.6).

**Most panel ML rules do not fit our current registry (#425).** The flagship equity strategies (GKX neural nets, IPCA, Didisheim et al. MSRR, Kozak et al. SDF and FDI lasso) need thousands of CRSP–Compustat stocks and 36–153 firm characteristics. Our free registry (`registry/datasets/`) holds ETF and stock prices (`yahoo-finance`), macro series (`fred`), French portfolios (`french-library`), SEC filings (`sec-xbrl`, `sec-text`, `sec-insiders`, `sec-13f`) and option summaries (`optionsdx`). It has no multi-thousand-stock CRSP panel. Under `strategies.checked`'s gross ≤ 1 cap and realistic costs, large cross-sectional neural networks cannot run here today. Two parts of the survey do fit our data and horizons:

- **OHLCV chart patterns (#1013).** Jiang, Kelly and Xiu's (2023) daily OHLCV CNN uses only open, high, low, close and volume bars that `yahoo-finance` already supplies. Its main pattern reduces to buying assets closing near their recent low. #1013 reviews that primary paper for exact rules, turnover and net-of-cost survival before building anything under #425.
- **Cost-aware aim-portfolio smoothing (#1012, #614).** Our portfolio evaluator (`open_familyoffice/portfolios.py`) currently supports equal, fixed and inverse-volatility weights. Chapter 5.1 shows plug-in sample mean–variance weights fail out of sample. Chapter 5.6.1 shows one-step partial adjustment under trading costs (Jensen et al., 2022) beats cost-agnostic rebalancing. #1012 reviews that paper to check net-of-cost gains for #614.

**Text and LLM rules keep our strict cutoff and disclosure gates (#417–#420).** Section 3.10.1 shows that simple dictionaries (`loughran-mcdonald-dictionaries.md`, #417) lose word order and context compared with supervised models and LLM embeddings. However, the survey ignores LLM pre-training leakage. Our repo must keep the stricter rule from `gpt-sentiment-lookahead.md` (#419) and #420. Test any LLM reading of `sec-text` filings (#568, `lazy-prices.md` #418) only on filing dates strictly after the model's training cutoff, and retain `verdict.py`'s leakage note.

**Out-of-sample testing matches our splitters, but our verdict stays stricter.** Section 3.2 recommends temporally ordered train–validation–test blocks with an embargo, rolling windows under regime change and economic Sharpe evaluation over R². That matches `open_familyoffice/evaluation/stats/splits.py` (#10, contiguous blocks with purge and embargo h) and `open_familyoffice/evaluation/search.py` (#435, counting inner grids as trials). It also matches `verdict.py`, which judges net-of-cost returns rather than R². Two points go further here than in the survey:

- **Multiple-testing tension.** Section 4.6.2 notes that strict FDR control can be conservative for trading compared with Bayesian shrinkage (Jensen et al., 2021). Our harness already separates statistical screening (`verdict.py` DSR and StepM, and `graph.py` BH FDR) from portfolio combination. Changing that decision rule belongs to the maintainer (`PROTOCOL_VERSION`).
- **Keep prevailing-mean R² and cost gating.** As noted in `virtue-of-complexity.md`, #551 should still benchmark R² against the prevailing mean on unstandardized returns, not against zero as Table 3.4 does.

**Skip reinforcement learning for now.** Section 5.6.2 concludes that RL adds value mainly for large marginal traders whose order flow moves prices. At family-office scale (`CAPITAL = 100_000.0`, price-taker assumptions in `costs.py`), supervised learning with explicit cost penalties is simpler, cheaper and better grounded than RL.
