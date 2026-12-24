# Accounting for News

**Citation.** Ziyao Wang (Department of Mathematics and Statistics, Texas Tech University), Svetlozar T. Rachev (Texas Tech University) and Frank J. Fabozzi (Carey Business School, Johns Hopkins University). "Accounting for News". [arXiv:2611.36771](https://arxiv.org/abs/2611.36771) v1, 27 November 2026, q-fin.GN. Preprint, no venue given. The code is "available from the corresponding author on request". The data come from CRSP, Compustat, I/B/E/S, OptionMetrics and Thomson Reuters through WRDS. The licence doesn't let the authors share them. The filings are public on EDGAR. The encoder is the Hugging Face checkpoint `Diamegs/PIT-4B-201312`, revision `6a3b2e1`. The authors state no funding and no conflicts. They state that they used a language model, Claude, to polish the text and for part of the data processing.

Issue #950 took the title and the date from #941's digest. Both agree with the source. The issue's short description, "economic units for news embeddings", fits the paper. The paper's news is 8-K filings, not press articles.

**Status.** **Not applicable.** The method needs the text of 8-K filings and a 4-billion-parameter encoder with a point-in-time training cut-off. The repo has neither. Its only tradable result is a weekly sort before costs, and its spread is zero in the largest third of firms, where the repo trades. A follow-up issue (#1863) reviews the point-in-time encoder, which bears on the leakage rule.

**Read.** Read on 2026-12-03 through a web-fetch subagent, which read the arXiv abstract page and the HTML of v1 in parts by offset. These parts came back as the source's own text: Sections 1–6 with Tables 1–5, and the data and code statement. So did Appendices A and B, Appendix C.1–C.6, and Tables D1–D8. Tables D9–D13 and Appendix E came back only as a summary, so this page uses no number from them. We did not see Figures 1–3, only their captions. A model read the source for us.

## Summary

**Claim.** A text's meaning, in economic units, is the change that it causes in an expected outcome, such as a return or sales growth. Text on 8-K filing days explains 5.5% of the event-day return's variance. Part of the price move that the text explains reverses within a week. Sales growth over the next year confirms 28% of it.

**Method.**

- **The definition.** A text's "concept" for outcome $Y$ is $E[Y \mid G] - E[Y \mid F]$. $F$ is the public state at the close before the event day, and $G$ is $F$ with the text added. A text that adds no information has a concept of zero. The unit is the unit of $Y$, here log points.
- **The identity.** The event-day return is split exactly into later fundamental growth, payouts, later returns, and the change in price to fundamentals, over a horizon $H$. Each part's share of the text-driven move is a ratio of covariances. The shares sum to one at each horizon.
- **The text.** 8-K and 8-K/A filings from 2014 to 2023 by CRSP common-stock firms that match Compustat. There are 465,826 filings and 406,233 firm-days for 6,213 firms with a price of at least $1. The event day is the first trading day whose close follows EDGAR's acceptance time.
- **The encoder.** PIT-4B of Kelly et al. (2026), with about 4 billion parameters. Its checkpoint read text only up to December 2013, before the sample starts. A filing's vector is the mean of the last layer over its first 2,048 tokens. The "novelty" vector subtracts a weighted mean of the firm's earlier event-day vectors.
- **The estimate.** A ridge regression, linear in the novelty vector, after a first step removes what the state explains. It uses cross-fitting with an orthogonal score (Chernozhukov et al., 2018). Standard errors cluster by firm and use Driscoll–Kraay.
- **Two fits.** The baseline cross-fits over 39 quarters, with a gap of 2 to 38 months between training and test data. The chronological fit uses only earlier data at each step, and covers 2017 to 2023.
- **Baselines.** Days with no news (414,961 firm-days), and a placebo that gives each firm another firm's vector from the same day. Variants of the text use the title only, the first 256 tokens, or no novelty step.

**Findings, as the source reports them.** All numbers are from the source's own text. Standard errors are in brackets.

| Setting | Measure | Value |
| --- | --- | --- |
| Table 1, baseline, 2014–2023 | Text share of event-day return variance | 5.49% (0.18) |
| Table 5, chronological, 2017–2023 | Text share of event-day return variance | 4.71% (0.17) |
| Table 1 | Share, close to open / open to close | 6.81% (0.22) / 0.43% (0.04) |
| Table 1 | Share, smallest third / largest third | 5.83% (0.27) / 3.30% (0.18) |
| Table 1 | Share, with a press release / without | 6.18% (0.20) / 1.55% (0.23) |
| Variants | Share, title only / first 256 tokens / no novelty | 1.70% (0.11) / 2.45% (0.15) / 4.63% (0.16) |
| Placebo, firms swapped in a day | Text share | −0.001% (0.002) |
| Table D5, one week | Offset share, text part / remainder | −0.114 (0.016) / −0.002 (0.007) |
| Chronological, one week | Offset share, text part | −0.119 (0.021) |
| One quarter | Offset share, text part / remainder | −0.308 (0.074) / −0.058 (0.018) |
| Table 2, one year | Share of the text-driven move that sales growth confirms | 0.28, 95% set 23% to 35% |
| Table 3, chronological, 2017–2023, weekly | Top minus bottom fifth by the text part | 38.9 bp (t = 3.49) |
| Table 3 | The same sort, by the remainder / by the whole move | 13.7 bp (t = 1.26) / 28.5 bp (t = 2.53) |
| Table 3 | Text sort, smallest third / middle / largest | 56.2 bp (t = 3.74) / 30.1 bp (t = 2.21) / 0.3 bp (t = 0.02) |
| Table 3 | Text sort, earnings days / other event days | 65.5 bp (t = 4.46) / 18.3 bp (t = 1.26) |
| Table D4 | Day-after text share when the window keys on the calendar date | 1.78% |

## Where the claims go beyond the evidence

**The sort is before costs.** The authors state that they deduct no trading costs, and that spreads are largest in small stocks. The spread of the weekly sort comes from the smallest third. In the largest third it is 0.3 bp. So the paper shows a measure of news, not a strategy.

**A linear readout gives one answer of many.** The authors state that the shares refer only to the part of the text that a linear function captures. Another class of readout can give other shares.

**The identity says what followed, not why.** The authors state this. A reversal can come from overreaction, discount-rate news, slow trading or later news. The data can't tell these apart.

**Some choices see the test period.** The baseline fit picks its ridge penalty on 2014–2019 quarters, which overlap the test quarters. The state uses Compustat data that firms can restate. The paper's own chronological fit removes most of this, and its numbers are close to the baseline.

**Many horizons, no correction.** The paper reports six or seven horizons and several outcomes and subsamples. We saw no correction for multiple tests. The main one-week and one-year results have z-statistics near 7 and 8, so a correction would not change them.

**One market, one decade.** The sample is US 8-K filers from 2014 to 2023. The authors note that a decade holds only about ten independent one-year periods.

**Credit.** The authors fix the event day to EDGAR's acceptance time, and they show what goes wrong without it. They use an encoder whose training text ends before the sample. They run a placebo, a chronological fit and a simulation of interval coverage.

## Use in this repo

**The repo has no 8-K text.** `sec-text` keeps the text of 10-K, 10-Q and S-1 filings (#568). `sec-edgar` keeps only the 8-K item flags and acceptance times (#567). The method also needs a 4-billion-parameter encoder run over every filing. This page opens no issue to add either, because the result gives no edge after costs in the stocks that the repo trades.

**The acceptance-time rule is the repo's rule.** `open_familyoffice/data/filings/earnings.py` maps each 8-K Item 2.02 release to the first New York close after its acceptance time. The paper uses the same event day. Its Table D4 shows the cost of the error: keying on the calendar date gives a false day-after text share of 1.78%. That supports the repo's choice, and changes nothing.

**Large firms show no text signal.** The weekly sort's spread is 0.3 bp (t = 0.02) in the largest third of firms. `pead-sp100-sue` trades only S&P 100 members. So the paper gives no reason to expect a text signal there, beyond the earnings surprise that the strategy already uses.

**The point-in-time encoder bears on O10.** `docs/soundness.md` O10 counts, for a strategy that calls a language model, only evidence after the model's release. A model trained only on text up to a fixed date would let a backtest count evidence after that date instead. [`scaling-past-memorization.md`](scaling-past-memorization.md) shows that later training doesn't remove memory. A point-in-time model avoids the problem by design. #1863 reviews Kelly et al. (2026), which builds these models, to see whether O10 can accept them.

**The unit is useful for #812.** #812 measures emotions as words per 1,000 from GDELT counts (`docs/emotions.md`). Those scores have no economic unit. The paper's concept, an expected revision in log points, is a way to give a text measure a unit. GDELT gives the repo no text to encode. So this is a note for #812's paper, not a change to its tests.

**The reversal is a result for #812's sign.** The text-driven part of an event-day move reverses by 11% within a week, and by 31% within a quarter. #812 signs each emotion's test before it runs. This is evidence for a reversal after news, at least for 8-K text in small firms. We add it to #812 as a comment.
