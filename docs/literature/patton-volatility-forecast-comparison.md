# Volatility Forecast Comparison Using Imperfect Volatility Proxies

**Citation.** Andrew J. Patton (Department of Economics, Duke University, and Oxford-Man Institute of Quantitative Finance, University of Oxford). "Volatility forecast comparison using imperfect volatility proxies." *Journal of Econometrics* 160(1), 246–256, January 2011. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034). Available online 6 March 2010, copyright 2010 Elsevier B.V. The PDF prints no received, revised or accepted dates. An earlier draft circulated from the Financial Markets Group, London School of Economics. That draft appeared first in March 2004 and became UTS QFRC Research Paper 175 on 13 April 2006. The Leverhulme Trust funded the work under Grant F/0004/AF. Footnote ✩ links MATLAB code and the IBM dataset at [`public.econ.duke.edu/~ap172/code.html`](https://public.econ.duke.edu/~ap172/code.html) (`Patton_robust_loss_apr06.zip`).

**Mismatches.** Crossref leaves `affiliation` empty, while the PDF lists Duke University and Oxford-Man Institute. The PDF states `Available online 6 March 2010`, Crossref `created` is 9 March 2010, Crossref `published-print` is January 2011, and RePEc lists 2 February 2011. Patton's webpage abstract matches the April 2006 working paper sentence order, whereas the published PDF swaps the opening two sentences. The 11-page journal article cuts several items from the 40-page 2006 working paper. Specifically, it omits Example 1, Proposition 5's moment conditions, Mincer–Zarnowitz Table 3, and Appendix 1 simulations. It adds Proposition 3 on homogeneity.

**Status.** **Used.** [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py) (`qlike`) and [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) score variance forecasts by Patton's QLIKE and MSE losses for [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md). [`wavelet-arima-garch-volatility.md`](wavelet-arima-garch-volatility.md) also relies on Patton's result for its volatility-forecast checklist, and open issue #2076 reuses the same losses.

**Read.** Read on 2026-12-05 through a `web-fetch` subagent from the 11-page published Elsevier PDF hosted on Andrew Patton's Duke webpage. The subagent also checked Crossref, RePEc, the April 2006 UTS working paper, and the MATLAB replication archive. It extracted all 11 pages with `pdftotext` and read Sections 1 to 5, all 13 footnotes, and Tables 1 to 3 verbatim. It also read Figures 1 to 3, the Appendix proofs of Propositions 1 to 4, and all 48 references verbatim. It rendered pages 1 to 10 to PNG and visually checked every equation, table, figure and proof. I checked the extracted text of Sections 1.1 to 5 directly. I did not read Patton and Sheppard (2009) or Hansen and Lunde (2006).

## Summary

**Claim.** Comparing volatility forecasts with a noisy proxy can rank an imperfect forecast ahead of the true conditional variance under many common loss functions. A loss function preserves the true ranking under any conditionally unbiased proxy if and only if it belongs to a specific linear-exponential class. Adding scale invariance narrows that class to a one-parameter homogeneous family that nests MSE and QLIKE.

**Method.**

- **Setup and Definition 1.** Let $r_t$ be a return with $E_{t-1}[r_t] = 0$ and latent conditional variance $\sigma_t^2 = E_{t-1}[r_t^2]$. Forecasts $h_{it} \in \mathcal{H} \subset \mathbb{R}_{++}$ are primitive, with no estimation uncertainty. Patton calls a loss $L(\hat\sigma^2, h)$ `robust` in Definition 1 if expected-loss rankings match under $\hat\sigma_t^2$ and $\sigma_t^2$. This equivalence must hold for any two forecasts $h_{1t}, h_{2t}$ and any conditionally unbiased proxy with $E_{t-1}[\hat\sigma_t^2] = \sigma_t^2$. Footnote 6 notes that this property means invariance to proxy noise, not Huber (1981) resistance to outliers.
- **Assumptions A1 to A5.** A1 requires $E_{t-1}[\hat\sigma_t^2] = \sigma_t^2$, and A2 requires an absolutely continuous proxy distribution on $\mathbb{R}_+$. A3 requires a twice continuously differentiable loss with a unique minimum at $\hat\sigma^2 = h$. A4 requires an interior optimum $h_t^* = \sigma_t^2 \in \operatorname{int}(\mathcal{H})$ on compact $\mathcal{H} \subset \mathbb{R}_{++}$. A5 requires finite conditional moments of $L$ and its first two derivatives in $h$.
- **Propositions 1 to 4 (under A1 to A5):**
  - **Proposition 1 (Eq. 23):** $L$ satisfies Definition 1 if and only if $L(\hat\sigma^2, h) = \tilde{C}(h) + B(\hat\sigma^2) + C(h)(\hat\sigma^2 - h)$. Here $B$ and $C$ are twice continuously differentiable, $C' < 0$ on $\mathcal{H}$, and $\tilde{C}' = C$. Setting $B(\hat\sigma^2) = -\tilde{C}(\hat\sigma^2)$ normalizes $L(h, h) = 0$.
  - **Proposition 2:** MSE is the only Definition-1 loss that depends solely on the forecast error $\hat\sigma^2 - h$. QLIKE is the only one that depends solely on the standardised error $\hat\sigma^2 / h$.
  - **Proposition 3:** Rankings of two imperfect forecasts stay invariant to data rescaling ($a\hat\sigma^2, ah$ for $a > 0$) when $L$ is homogeneous of order $k$. A non-homogeneous loss from Proposition 1 can reverse the ranking under rescaling.
  - **Proposition 4 (Eq. 24):** One scalar parameter $b$ indexes the entire homogeneous Definition-1 subset, with degree of homogeneity $k = b + 2$. For $b \notin \{-1, -2\}$:

    $$L(\hat\sigma^2, h, b) = \frac{\hat\sigma^{2b+4} - h^{b+2}}{(b+1)(b+2)} - \frac{h^{b+1}(\hat\sigma^2 - h)}{b+1}.$$

    At $b = -1$ the loss is $h - \hat\sigma^2 + \hat\sigma^2 \log(\hat\sigma^2/h)$. At $b = -2$ it is QLIKE, $\hat\sigma^2/h - \log(\hat\sigma^2/h) - 1$ (order 0). MSE is $b = 0$ (order 2, symmetric). Choices with $b < 0$ penalize under-prediction more heavily than over-prediction, while $b > 0$ does the reverse.
- **Nine loss functions and proxy models.** Section 2 evaluates MSE, QLIKE ($\log h + \hat\sigma^2/h$), MSE-LOG, MSE-SD, MSE-prop (HMSE), MAE, MAE-LOG, MAE-SD and MAE-prop (MAPE or HMAE). Section 2.1 tests daily squared returns $r_t^2$ under general, Student-$t(\nu)$ and normal returns. Section 2.2 tests realised variance $RV_t^{(m)}$ and Parkinson's (1980) adjusted log range $RG_t^{*2} = RG_t^2 / (4 \log 2)$. That analysis assumes a zero-mean Brownian motion with constant intraday volatility and no jumps.
- **Empirical application.** Section 4 compares a 60-day rolling variance against RiskMetrics ($\lambda = 0.94$) on IBM daily open-to-close TAQ returns. The sample runs from January 1993 to December 2003, with 272 initialization days and 2,500 out-of-sample days (January 1994 to December 2003). Patton runs Diebold–Mariano–West (DMW) tests across $b \in \{1, 0, -1, -2, -5\}$. He tests daily squared returns and 65-min ($m=6$), 15-min ($m=26$) and 5-min ($m=78$) realised variances.

**Findings, as the source reports them.**

Optimal forecasts $h_t^*$ when using daily squared returns $\hat\sigma_t^2 = r_t^2$ (Table 1, p. 250):

| Loss function | General $F_t(0, \sigma_t^2)$ | Student-$t$, $\nu = 6$ | Student-$t$, $\nu = 10$ | Normal ($\nu \to \infty$) |
| --- | --- | --- | --- | --- |
| MSE | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ |
| QLIKE | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ |
| MSE-LOG | $\exp\{E_{t-1}[\log \varepsilon_t^2]\}\sigma_t^2$ | $0.22\sigma_t^2$ | $0.25\sigma_t^2$ | $0.28\sigma_t^2$ |
| MSE-SD | $(E_{t-1}[\lvert\varepsilon_t\rvert])^2\sigma_t^2$ | $0.56\sigma_t^2$ | $0.60\sigma_t^2$ | $0.64\sigma_t^2$ |
| MSE-prop (HMSE) | $\operatorname{Kurtosis}_{t-1}[r_t]\sigma_t^2$ | $6.00\sigma_t^2$ | $4.00\sigma_t^2$ | $3.00\sigma_t^2$ |
| MAE / MAE-LOG / MAE-SD | $\operatorname{Median}_{t-1}[r_t^2]$ | $0.34\sigma_t^2$ | $0.39\sigma_t^2$ | $0.45\sigma_t^2$ |
| MAE-prop (MAPE, numerical) | n/a | $2.73\sigma_t^2$ | $2.55\sigma_t^2$ | $2.36\sigma_t^2$ |

Optimal forecasts $h_t^*$ under zero-mean constant-volatility Brownian motion using adjusted range $RG_t^{*2}$ and realised variance $RV_t^{(m)}$ (Table 2, p. 251):

| Loss function | Adjusted range $RG_t^{*2}$ | RV, $m = 1$ | RV, $m = 13$ (30-min) | RV, $m = 78$ (5-min) | $m \to \infty$ |
| --- | --- | --- | --- | --- | --- |
| MSE | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ |
| QLIKE | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ | $\sigma_t^2$ |
| MSE-LOG (simulated/numerical) | $0.85\sigma_t^2$ | $0.28\sigma_t^2$ | $0.91\sigma_t^2$ | $0.98\sigma_t^2$ | $\sigma_t^2$ |
| MSE-SD | $0.92\sigma_t^2$ | $0.56\sigma_t^2$ (Taylor approx.) | $0.96\sigma_t^2$ | $0.99\sigma_t^2$ | $\sigma_t^2$ |
| MSE-prop (HMSE) | $1.41\sigma_t^2$ | $3.00\sigma_t^2$ | $1.15\sigma_t^2$ | $1.03\sigma_t^2$ | $\sigma_t^2$ |
| MAE / MAE-LOG / MAE-SD | $0.83\sigma_t^2$ | $0.45\sigma_t^2$ | $0.95\sigma_t^2$ | $0.99\sigma_t^2$ | $\sigma_t^2$ |
| MAE-prop (MAPE, simulated/numerical) | $1.19\sigma_t^2$ | $2.36\sigma_t^2$ | $1.10\sigma_t^2$ | $1.02\sigma_t^2$ | $\sigma_t^2$ |

- **Range proxy efficiency (p. 250).** Under the Brownian DGP, $E_{t-1}[RG_t^2] = 4 \log(2)\,\sigma_t^2 \approx 2.7726\sigma_t^2$. Rescaling gives $RG_t^{*2} = RG_t^2 / (4 \log 2)$ with $\operatorname{MSE}_{t-1}[RG_t^{*2}] \approx 0.4073\sigma_t^4$, roughly one-fifth the MSE of daily squared returns ($2\sigma_t^4$). Under MSE-SD, $RG_t^{*2}$ yields $h_t^* = \frac{2}{\pi\log 2}\sigma_t^2 \approx 0.9184\sigma_t^2$, close to $m = 6$ intraday intervals.
- **QLIKE versus MSE properties (pp. 251–252).** Under Gaussianity, QLIKE's standardised error $\hat\sigma^2/h$ has conditional variance near 2 regardless of volatility level, whereas MSE's error $\hat\sigma^2 - h$ has variance proportional to $\sigma^4$. Patton cites Patton (2006) for DMW moment conditions. MSE needs $E[\hat\sigma_t^8] < \infty$ and $E[h_{it}^4] < \infty$, while QLIKE needs $E[\hat\sigma_t^{4+\delta}] < \infty$ and $E[h_{it}^{2/e+\delta}] < \infty$. He cites Patton and Sheppard (2009) for higher DMW test power under QLIKE than under MSE.

DMW $t$-statistics comparing 60-day rolling variance against RiskMetrics on IBM, January 1994 to December 2003 (Table 3, p. 253). $T = 2,500$, positive favours RiskMetrics, and `*` marks $\lvert t\rvert > 1.96$:

| Loss parameter $b$ | Daily $r_t^2$ | 65-min RV | 15-min RV | 5-min RV |
| --- | --- | --- | --- | --- |
| $b = 1$ | $-1.58$ | $-1.66$ | $-1.30$ | $-1.35$ |
| $b = 0$ (MSE) | $-0.59$ | $-0.80$ | $-0.03$ | $-0.13$ |
| $b = -1$ | $1.30$ | $1.04$ | $1.65$ | $-1.55$ |
| $b = -2$ (QLIKE) | $1.94$ | $2.21^*$ | $2.73^*$ | $2.41^*$ |
| $b = -5$ | $-0.17$ | $0.25$ | $1.63$ | $0.65$ |

## Where the claims go beyond the evidence

**No Diebold–Mariano power simulation appears in this paper.** Patton (2011) runs no Monte Carlo comparison of DMW size or power across loss functions. The claim that QLIKE gives higher DMW power than MSE rests on a citation to Patton and Sheppard (2009). It also rests on an analytical variance-scaling argument and one empirical stock (IBM). Similarly, the moment conditions and Mincer–Zarnowitz tests reside only in the 2006 working paper.

**Analytical range and RV rates rely on an idealized DGP.** Table 2 assumes zero drift, no jumps, and constant volatility within the trading day. Footnote 11 notes that under Gonçalves and Meddahi's (2009) two-factor stochastic-volatility diffusion, distortions for non-invariant losses are much larger than Table 2 reports.

**The theory excludes biased proxies.** Patton keeps Assumption A1 ($E_{t-1}[\hat\sigma_t^2] = \sigma_t^2$) throughout the paper. He does not derive how MSE or QLIKE behaves when $E_{t-1}[\hat\sigma_t^2] = c\,\sigma_t^2$ with $c \neq 1$, or when bias varies over time. Proposition 3 rescales both proxy and forecast together, not the proxy alone.

**A narrow empirical test without the range proxy.** Section 4 evaluates one liquid stock (IBM) over one decade (1994–2003) using two biased industry rules (60-day rolling variance and RiskMetrics). It omits GARCH and HAR models, and it never tests Parkinson's range proxy empirically in Table 3 despite highlighting it in Section 2.2.

**Primitive forecasts and boundary behavior.** The proofs treat forecasts as primitive, ignoring estimation error (Footnote 5), and restrict $h$ to a compact positive set $\mathcal{H} \subset \mathbb{R}_{++}$. Moreover, the normalized QLIKE formula in Eq. (24) diverges when $\hat\sigma_t^2 = 0$ (such as a zero-return day), whereas Eq. (6) stays finite at $\hat\sigma_t^2 = 0$.

**Proxy-noise invariance is not outlier immunity, nor agreement across imperfect models.** As Table 3 shows, MSE and QLIKE can disagree in sign when neither forecast is optimal. And neither loss resists outliers in Huber's sense, although QLIKE damps volatility-level spikes better than MSE.

**Credit.** Patton states nearly every limitation explicitly. He warns that Parkinson's scaling constant $1/(4\log 2)$ depends critically on the assumed DGP (p. 250). He flags microstructure bias at high frequencies and in illiquid stocks (pp. 252–253), and distinguishes Definition 1 from Huber outlier resistance (Footnote 6). He notes that proxy noise still inflates loss levels and lowers power (pp. 246, 248), and releases both his MATLAB code and IBM data.

## Use in this repo

**Point 1: exact conditions, noise-invariant family and the repo's QLIKE code.** [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py) defines `qlike(realised, forecast)` as `RV/F - ln(RV/F) - 1`, which matches Patton's Proposition 4 at $b = -2$ (Eq. 24) exactly. Its squared error matches $b = 0$. Three repo details follow directly from the proofs:

- `gm.qlike` diverges if `realised == 0`. In `scripts/gdelt_volume_model.py`, `parkinson()` returns `None` unless `high > low > 0`, so every scored variance is strictly positive. Future callers using daily squared returns can hit zero proxies. They should filter zero proxies or use Patton's unnormalized Eq. (6) form ($\log F + RV/F$), which gives identical loss differences when $RV > 0$.
- [`neural-sde-volatility-forecasting.md`](neural-sde-volatility-forecasting.md) flagged a paper whose QLIKE values were negative. That form is Patton's Eq. (6) without the $-\log\hat\sigma^2 - 1$ shift. It ranks models identically to Eq. (24) on the same proxy, though its raw levels cannot be compared directly across papers.
- Patton's Tables 1 and 2 back the four-point checklist in [`wavelet-arima-garch-volatility.md`](wavelet-arima-garch-volatility.md): reject MAE, RMSE, MAPE, HMSE and log-MZ $R^2$ when scoring variance forecasts against noisy proxies.

**Point 2: Parkinson's range proxy and Assumption A1.** `scripts/gdelt_volume_model.py` defines `parkinson(high, low)` as $(\ln H - \ln L)^2 / (4 \ln 2)$, which is Patton's exact adjusted range $RG_t^{*2}$ (Eq. 22). Patton proves A1 ($E_{t-1}[RG_t^{*2}] = \sigma_t^2$) only under zero-mean, constant-volatility, no-jump Brownian motion. He explicitly warns that the $4\log 2$ factor depends critically on that DGP (p. 250). Real equity bars break that DGP through discrete sampling, jumps, intraday volatility swings, and overnight gaps. Patton sidesteps overnight gaps in Section 4 by forecasting IBM open-to-close returns. Thus Parkinson's proxy is **not** guaranteed conditionally unbiased for close-to-close total variance. [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) (Limitations, line 151) narrows its claim correctly. That study tests forecasts of the Parkinson range variance itself, which satisfies A1 for its own conditional expectation. When #2076 revises that paper, it should add a note on line 26 and line 151. That note should state that Parkinson's $4\ln 2$ scaling depends on the Brownian DGP even for open-to-close variance.

**Point 3: QLIKE versus MSE in Diebold–Mariano tests.** Patton (2011) backs QLIKE over MSE through standardised-error variance stability ($\operatorname{Var} \approx 2$ vs $\propto \sigma^4$) and weaker moment needs cited from Patton (2006). He cites Patton and Sheppard (2009) for DMW power, and shows IBM's Table 3 where only QLIKE rejects at 5% ($t = 2.21$ to $2.73$). In [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) (Table 1), QLIKE ($z = -1.93$, $p = 0.027$, 0.11% gain) and MSE ($z = -2.06$, $p = 0.020$, 0.14% gain) agreed in sign. Neither passed Holm's 0.0167 threshold over 722 days. Keeping QLIKE as primary and reporting MSE beside it matches Patton's finding that two imperfect forecasts can differ across $b$. Any repo paper citing higher DMW test power for QLIKE over MSE should cite Patton and Sheppard (2009) alongside Patton (2011).

**No code change or new strategy issue.** [`open_familyoffice/evaluation/stats/scoring.py`](../../open_familyoffice/evaluation/stats/scoring.py) scores probability forecasts (`brier`, `log_score`, `compare`), while `qlike` sits in `scripts/gdelt_volume_model.py` for volatility studies. Patton (2011) proposes evaluation losses, not a trading strategy, so this review opens no strategy issue. A note on #2076 records the DGP-dependent scaling caveat for Parkinson's proxy and the Patton and Sheppard (2009) attribution for DMW power.
