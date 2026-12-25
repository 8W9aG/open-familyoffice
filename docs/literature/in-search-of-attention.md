# In Search of Attention

**Citation.** Zhi Da (University of Notre Dame), Joseph Engelberg (University of California at San Diego), and Pengjie Gao (University of Notre Dame). "In Search of Attention." *The Journal of Finance* 66(5), October 2011, pp. 1461–1499. [doi.org/10.1111/j.1540-6261.2011.01679.x](https://doi.org/10.1111/j.1540-6261.2011.01679.x). Open-access copy of the published article at [University of Notre Dame](https://academicweb.nd.edu/~zda/Google.pdf). Earlier working paper circulated on [SSRN 1364209](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1364209). The paper discloses no external grant funding. It acknowledges data from Frank Russell and Company (Russell 3000 membership) and Dow Jones & Company (news archive). Market System Incorporated (SEC Rule 11Ac1-5 / Dash-5 reports) and IPO SCOOP (IPO ratings) also supplied data. Additional data come from Google Trends, CRSP, Compustat, I/B/E/S, Nielsen Media Research, SDC, and Factiva. Benchmark series come from Kenneth French, Jay Ritter, and Jeffrey Wurgler's websites. The paper links no replication code.

**Status.** **Planned.** Directly informs the market psychology work in #812 and the strategy tests in #966. It also informs `registry/datasets/wikipedia-pageviews.yaml` (#964) and `docs/emotions.md` (#965). No code or strategy depends on it yet.

**Read.** Read on 2026-12-01 from the 39-page published *Journal of Finance* 66(5) PDF hosted on Zhi Da's Notre Dame webpage. I read all five sections (Introduction through Conclusion), Footnotes 1–17, Tables I–IX, and the captions of Figures 1–3 verbatim. I did not read the online Internet Appendix (`afajof.org/supplements.asp`). I also did not inspect the plotted curves in Figures 1–3 beyond their text captions and numbers stated in prose.

## Summary

**Claim.** Weekly Google Search Volume Index (SVI) for stock tickers directly measures retail investor attention, distinct from turnover, extreme returns, and media coverage. An abnormal spike in ticker search volume (`ASVI`) predicts higher stock prices over the next two weeks followed by an eventual reversal within the year. Pre-IPO search spikes also predict higher first-day IPO returns and stronger post-IPO underperformance among hot IPOs.

**Method.**

- **Russell 3000 sample and SVI queries.** All `3,606` stocks ever in the Russell 3000 index from January 2004 to June 2008 (`834,627` firm-weeks). Downloading weekly Google Trends ticker SVIs yields `468,413` valid non-zero firm-weeks (Google truncates rarely searched tickers to zero). Price-pressure tests drop stock-weeks priced below \$3. The authors also collect company-name SVI (`Name SVI`) and TV-advertised main-product SVI (`PSVI`, via Nielsen Media Research).
- **Abnormal attention (`ASVI`, Equation 1).** Weekly abnormal search volume is `ASVI_t = log(SVI_t) − log(Med(SVI_{t−1}, ..., SVI_{t−8}))`. Subtracting the log trailing 8-week median removes low-frequency trends and seasonalities while resisting single-week jumps.
- **Comparison and retail-trading tests.** Table II computes stock-level time-series correlations across weekly attention and news-sentiment proxies (including Harvard IV-4 and Loughran–McDonald negative word shares). Table III runs a weekly 4-variable VAR with a constant and time trend, using `10,000` block-bootstrapped panels (23-week blocks) for p-values. Table IV regresses `ASVI` on existing attention proxies with week fixed effects and firm-clustered standard errors (`411,930` obs, `2,435` firms). Table V links monthly log SVI changes to SEC Rule 11Ac1-5 (Dash-5) retail market and marketable-limit orders (100–9,999 shares), comparing Bernard L. Madoff Investment Securities against NYSE and Archipelago.
- **Price-pressure regressions (Tables VI–VII).** Weekly Fama–MacBeth (1973) cross-sectional regressions predict future DGTW characteristic-adjusted returns (bps) for weeks 1–4 and weeks 5–52. The authors demean all variables cross-sectionally, standardize independent variables to unit variance, and compute Newey–West (1987) standard errors with eight lags. Subsamples split the period around Google Trends' May 2006 launch and exclude ~7% manually flagged "noisy" generic tickers (such as `GPS`, `DNA`, `BABY`, `ALL`).
- **IPO sample (Tables VIII–IX).** Common-stock U.S. IPOs from 2004 to 2007 (`571` in SDC, priced at \$5 or above), queried by company name prior to listing. Only `185` IPOs have valid non-missing SVI. Cross-sectional regressions predict first-day returns and post-IPO weeks 5–52 cumulative returns (raw, industry-adjusted, and size/book-to-market-adjusted) with standard errors clustered by offering year-quarter.

**Findings, as the source reports them.** Fama–MacBeth slopes in Tables VI–VII are DGTW abnormal returns (bps) per 1-SD move (Newey–West 8-lag SEs in parentheses). Tables VIII–IX report OLS slopes with year-quarter clustered SEs.

| Setting | Metric / Predictor | Reported Value |
| --- | --- | --- |
| Table II, 2004–2008 weekly correlations | `log(SVI)` vs `Name SVI` / `\|Abn Ret\|` / `Abn Turn` | `0.093` / `0.059` / `0.035` |
| Table II, 2004–2008 weekly correlations | `log(SVI)` vs `News` / `ChunkyNews` / `Frac Neg H4` / `LM` | `0.050` / `0.034` / `0.023` / `0.014` |
| Table III, weekly VAR (lagged `log(SVI)`) | Next-week `log(turnover)` / `\|Abn Ret\|` / `Chunky News` | `+0.0532 (p=0.05)` / `+0.0046 (p=0.01)` / `+0.0683 (p=0.02)` |
| Table IV, `ASVI` panel (`411,930` obs, `2,435` firms) | `R²` of all existing attention proxies + week FE | `3.30%` to `3.32%` |
| Table V Panel A, Dash-5 (`108,954` obs, 100–9,999 sh.) | Monthly `ΔSVI` → `ΔOrder` / `ΔTurnover` | `+0.103 (0.0107)` / `+0.131 (0.0118)` (both `p < 0.01`) |
| Table V Panel B, Madoff vs NYSE/ARCH (matched `52,837` obs) | `ΔSVI × Madoff` → `ΔOrder` / `ΔTurnover` | `+0.109 (0.0328, p<0.01)` / `+0.0951 (0.0374, p<0.05)` |
| Table VI, Russell 3000 (`~1,499` stocks/wk), Week 1–4 | `ASVI` slope (bps) | `+18.742 (7.000)` / `+14.904 (7.561)` / `+3.850 (6.284)` / `−1.608 (6.903)` |
| Table VI, Russell 3000 (`1,414` stocks/wk), Weeks 5–52 | `ASVI` reversal slope (bps) | `−28.912 (17.162)` (`t = −1.69`, not significant at 5% or 10%) |
| Table VI, Russell 3000 interactions (Week 1 / Week 2) | `Log Market Cap × ASVI` (bps) | `−21.182 (6.508, p<0.01)` / `−15.647 (6.768, p<0.05)` |
| Table VI, Russell 3000 interactions (Week 1) | `Percent Dash-5 Volume × ASVI` / `APSVI` (bps) | `+3.552 (1.639, p<0.05)` / `−2.532 (0.930, p<0.01)` |
| Table VII Panel A, Jan 2004–May/Jun 2006 (`1,381`/wk) | `ASVI` Week 1 / Week 2 / Weeks 5–52 (bps) | `+20.061 (9.774)` / `+2.569 (7.730)` / `−5.037 (13.600)` |
| Table VII Panel B, Jun/Jul 2006–Jun 2008 (`1,645`/wk) | `ASVI` Week 1 / Week 2 / Weeks 5–52 (bps) | `+17.105 (10.078)` / `+30.205 (12.676)` / `−58.280 (31.307)` |
| Table VII Panel C, excl. noisy tickers (`1,187`/wk) | `ASVI` Week 1 / Week 2 / Weeks 5–52 (bps) | `+19.294 (8.299)` / `+16.593 (8.472)` / `−27.370 (19.438)` |
| Section IV.B, 2004–2007 IPOs (`N = 185` of `571`) | High vs low pre-IPO `ASVI` first-day return | `16.98%` vs `10.90%` (diff `+6.08%`, `p < 0.01`) |
| Table VIII, IPO first-day return (`N = 185`) | `ASVI` univ. (col 1) / full controls (col 9) | `+0.275 (0.101, R²=0.052)` / `+0.189 (0.0705, R²=0.340)` |
| Table IX, post-IPO `[w+5, w+52]` (`N = 185`, full col 6) | `ASVI × First-Day Return` raw / ind.-adj. / size-BM-adj. | `−3.330 (1.438)` / `−2.456 (1.038)` / `−2.239 (1.244)` (`R² ≤ 0.020`) |

## Where the claims go beyond the evidence

**Short 4.5-year sample with a statistically insignificant full-sample reversal.** The Russell 3000 dataset covers only January 2004 to June 2008 (4.5 years, before the late-2008 financial crisis). In Table VI, the headline Weeks 5–52 reversal (`−28.912` bps, `SE = 17.162`, `t = −1.69`) is insignificant at both 5% and 10%. In Panel A (2004–2006), the Week 2 continuation (`+2.569` bps) and Weeks 5–52 reversal (`−5.037` bps, `SE = 13.600`) disappear completely. Even in Panel C (excluding noisy tickers), the full-sample reversal remains insignificant (`−27.370`, `SE = 19.438`).

**Zero trading costs, no portfolio statistics, and small-stock concentration.** The authors report Fama–MacBeth cross-sectional slopes but never evaluate a tradable portfolio, Sharpe ratio, turnover, or drawdown. On page 1481, they note that positive price pressure exists **only in the smaller half** of Russell 3000 stocks. Capturing `+33.6` bps gross over two weeks on smaller, retail-heavy stocks requires rapid weekly turnover. Bid-ask spreads, commissions, and short-term capital gains taxes can wipe out that edge.

**Severe Google truncation and non-point-in-time data.** Google Trends returns missing or zero values for `43.9%` of Russell 3000 firm-weeks (`366,214` of `834,627`) and `67.6%` of common-stock IPOs (`386` of `571`), using an undisclosed threshold. In addition, Google Trends did not launch publicly until May 2006, so Panel A (January 2004–May 2006) could not be traded in real time. Google Trends also calculates SVI from a random subsample that changes across downloads (Footnote 4) and rescales each series by its full-window average. While the log-ratio `ASVI` cancels a constant multiplier, sampling noise and retroactive rescaling break strict point-in-time reproducibility, as [robinhood-attention-trading.md](robinhood-attention-trading.md) notes.

**Weak IPO reversal explanatory power and small sample.** Only `185` IPOs survive Google's truncation. In Table IX, neither `ASVI` nor `First-Day Return` alone predicts post-IPO returns. Only their interaction is significant, and the regressions explain just `0.1%` to `2.0%` of cross-sectional variance (`R² = 0.001` to `0.020`).

**Internal discrepancies in the published *Journal of Finance* text.** Six small errors appear verbatim in the published 2011 PDF:

1. Page 1483 calls the January 2004–June 2008 sample `"our short 5 1/2-year sample"`, although it spans 4.5 years (54 months).
2. Table VII's text and caption define Panels A and B as January 2004–May 2006 and June 2006–June 2008, while the panel headers print `January 2004 to June 2006` and `July 2006 to June 2008`.
3. In Table VII Panel B columns (2) and (3), every standard error prints with a minus sign instead of parentheses (such as `−12.676` and `−9.711`).
4. Page 1492 describes Figure 3 Panel B (weeks 5–52 long-run IPO returns) as `"The difference between the two average first-day returns is about 9.11%"`.
5. Table IX's caption states `"during the 4 to 12 months after the IPO"` in sentence one, then defines the window as `[w+5, w+52]` (weeks 5 to 52, roughly months 2 to 12) in sentence two.
6. Table VIII column (4) prints `R² = −0.001` (labeled `R²` rather than adjusted `R²`), and Table IX Panel B drops `R²` from `0.010` to `0.001` when adding an interaction. Table I and Footnote 9 also cite `Loughran and McDonald (2010)` and `Engelberg, Sasseville, and Williams (2010)` while the References list `2011`.

**Credit.** The authors candidly admit the insignificant full-sample Weeks 5–52 reversal (`t = −1.69`) and the May 2006 public launch boundary. They also flag Google Trends' random sampling, silent truncation, and the `7%` generic-ticker noise problem. They test `PSVI` and IPO SCOOP ratings to separate retail price pressure from fundamental news and anticipation.

## Use in this repo

**Why we use Wikipedia pageviews instead of Google Trends (#964, `wikipedia.py`).** Da, Engelberg, and Gao show why raw attention counts are valuable. However, their Google Trends feed fails our point-in-time standard because of random subsampling, silent truncation, and retroactive rescaling. Our registered `registry/datasets/wikipedia-pageviews.yaml` (#964, `open_familyoffice/data/macro/wikipedia.py`) solves those flaws. Wikimedia's REST API returns exact, unscaled daily human view counts (`agent=user`) from `2015-07-01` onward, and every ticker's `wikipedia` field in `registry/tickers/*.yaml` resolves ambiguous names explicitly (avoiding the `7%` noisy-ticker problem).

**Adopt the trailing-median log-ratio `ASVI` transform as a point-in-time attention feature (#965, #966).** Equation (1) (`log(SVI_t) − log(Med(SVI_{t−1}, ..., SVI_{t−8}))`) is strictly causal, scale-invariant, and resistant to single-period spikes. In #966, we can compute the exact point-in-time equivalent on weekly or daily `wikipedia-pageviews` (and GDELT `mentions` from `registry/datasets/gdelt.yaml`) using only past bars (`Store.as_of`, checked by `open_familyoffice/evaluation/oracle.py`).

**Keep attention separate from news emotion and test their interaction (#812, #965, #966).** Table II proves that revealed retail attention has near-zero correlation with news negative tone (`r = 0.014` for Loughran–McDonald, `0.023` for Harvard IV-4). That supports `docs/emotions.md` (#965), which keeps `mentions` and `wikipedia-pageviews` separate from the eight NRC-style emotion scores and Loughran–McDonald tone in `open_familyoffice/data/macro/emotions.py`. In #966, we should test attention spikes alone (Barber–Odean buy pressure) and attention interacted with emotion (`attention × fear` or `attention × joy`) as distinct pre-registered hypotheses inside one trial family (`open_familyoffice/evaluation/trials.py`, `selection.py`).

**Pre-register both horizons and enforce realistic liquidity and cost gates (#966).** Da, Engelberg, and Gao's positive pressure appears only in smaller, retail-heavy stocks over weeks 1–2 (`+33.6` bps gross), with weak reversal over weeks 5–52. Any attention-driven strategy tested in #966 must therefore run through `open_familyoffice/evaluation/harness.py` under `ibkr-us-stocks` with lagged spreads (`open_familyoffice/costs/spreads.py`), volume participation caps (`open_familyoffice/costs/fills.py`), borrow fees (`open_familyoffice/costs/costs.py`), and after-tax accounting (`open_familyoffice/costs/tax.py`). It should test both the short-horizon continuation leg (1–2 weeks) and longer-horizon reversal leg (weeks 5–52). That test checks whether our liquid S&P 100 and ETF registry shows any net edge after costs.
