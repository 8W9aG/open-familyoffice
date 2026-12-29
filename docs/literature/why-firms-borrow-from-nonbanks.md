# Why Do Firms Borrow Directly from Nonbanks?

**Citation.** Sergey Chernenko (Purdue University), Isil Erel (Ohio State University), and Robert Prilmeier (Tulane University). "Why Do Firms Borrow Directly from Nonbanks?" *Review of Financial Studies*, Volume 35, Issue 11, November 2022, pages 4902–4947. <https://academic.oup.com/rfs/article/35/11/4902/6546078>.

**Status.** **used**: explains the borrower-risk selection and spread premium in nonbank direct lending for `docs/tickers/ARCC.md` and `arcc-*` credit-regime strategies.

**Read.** Read via web search summaries of the *Review of Financial Studies* abstract and RePEc metadata on 2026-12-29. We did not read the full PDF or online appendices verbatim.

**Summary.**

- **Claim:** Middle-market firms borrow from nonbank direct lenders mainly because banking regulations restrict commercial banks from lending to unprofitable or highly leveraged borrowers. Nonbank loans carry much higher interest rates, showing firms pay for credit access rather than cheaper funding.
- **Method:** The authors hand-collect credit agreements for publicly traded middle-market firms from 2010 to 2015 and classify each loan as bank or nonbank. They estimate loan-choice regressions on borrower profitability, leverage, and regulatory thresholds, then compare interest spreads and non-price covenant terms after controlling for observable firm risk.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Middle-market loan sample (2010–2015) | About one-third of all loans come directly from nonbanks |
| Regulatory attribution | About two-thirds of nonbank lending stems from bank regulations |
| Borrower risk thresholds | Firms with negative EBITDA or debt-to-EBITDA above 6x shift sharply to nonbanks |
| Risk-adjusted interest spread | Nonbank loans charge roughly 190 basis points more than bank loans |

**Where the claims go beyond the evidence.**

- **Public middle-market sample only.** The dataset relies on SEC filings of public middle-market firms, whereas most BDC and private-credit loans fund private equity-sponsored private companies.
- **Zero-rate era window (2010–2015).** The sample covers a low-rate post-crisis expansion before the 2022–2024 rate-hiking cycle tested floating-rate borrower interest coverage.
- **Selection on unobservables.** Even with observable risk controls, firms rejected by regulated banks may carry hidden credit fragility that widens the 190 bps spread in downturns.
- **Summary-only reading.** Exact regression standard errors and covenant-level counts are not verified from verbatim tables here.

**Use in this repo.**

- **Explains `ARCC`'s yield and crash beta.** A ~190 bps spread over bank loans explains why BDCs deliver high income in calm expansions. That same risk mix drives severe equity drawdowns when high-leverage borrowers face stress.
- **Motivates credit-spread and trend gates.** If BDC portfolios hold borrowers that regulated banks cannot fund, cutting `ARCC` exposure when high-yield credit (`HYG`) or broad equity trends deteriorate should reduce tail losses.
- **Complements existing credit literature.** Alongside `do-credit-default-swaps-still-lead.md`, this review grounds why public credit benchmarks (`HYG`, `BKLN`) can serve as liquid market-pricing signals for less transparent middle-market loan books.
