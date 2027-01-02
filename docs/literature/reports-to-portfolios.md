# From Reports to Portfolios

## Citation

Yeguang Chi (University of Auckland), Jiangdong Hu (UC Irvine) and Thomas Zhang (University of Pittsburgh).
[From Reports to Portfolios: LLM-Based Stock Selection and the Value of Timely Execution](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7878478).
SSRN working paper 7878478, 28 December 2026 revision of the 20 August draft. SSRN posted it on 29 December.
The authors use licensed reports, CRSP returns and [Kenneth French's factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).
The paper gives scoring instructions but no public report archive or code link.

## Status

**Used.** The next-close result supports the one-bar delay in the [daily harness](../soundness.md). The rule predates this review.

## Read

On 2 January 2027 a model retrieved the abstract. I then checked the text of the maintainer's 33-page PDF with pdftotext.
I used sections 2–5, Tables I–VI and the appendix directly. I took the Figure 4 numbers from section 4.2.

## Summary

From 4 January 2021 to 30 April 2026 the authors track 1,337 trading days.
They match 347,672 reports from 252 brokers to 3,345 companies, including 673 reports before 2021.
GPT-4o mini scores each report from 1 to 20 on five business and five language measures.
The authors average the ten scores, then average reports within each broker and brokers within each company over ten trading days.

They buy stocks with a mean above 16, weight them equally each day and check each holding every five trading days.
They sell if the score no longer exceeds 16. New reports do not reset the clock.
Through October 2025 the authors use the date on the report when they lack a separate availability date.
That assumes the platform already had the report and the model could score it in time.

### Full sample

Table IV, panel A charges 10 basis points per dollar bought or sold. The last column tests annual four-factor alpha with five Newey–West lags.

| Fill | Annual net return | Annual alpha | p |
| --- | ---: | ---: | ---: |
| Same close | 25.56% | 10.47% | 0.005 |
| Next open | 14.71% | 1.37% | 0.695 |
| Next close | 10.39% | −2.53% | 0.457 |

At the same close, removing the score threshold gives −4.01% alpha (Table III).
Using only the five business scores gives 8.10%. The difference between the two scoring rules lacks significance (p = 0.501).

### Real-time scores, simulated trades

From November 2025 through April 2026 the authors saved scores daily. Only 21,735 of 45,317 met the first eligible day's 30-minute deadline.
Late scores can enter later within the original window. The next open uses the previous day's report window.
Table V, panel C starts from cash and covers 123 days. SPY gained 5.67% over that span.

| Score deadline | Fill | Cumulative net return | Annual alpha | p |
| --- | --- | ---: | ---: | ---: |
| None | Close | 17.08% | 2.27% | 0.837 |
| 30 minutes before close | Close | 16.06% | 0.92% | 0.930 |
| 9:25 a.m. Eastern | Next open | 17.85% | 4.00% | 0.726 |

## Where the claims go beyond the evidence

**Overnight gains and alpha measure different things.** Waiting until the open cuts net alpha by 9.10 percentage points (86.9%).
For 5,485 entries with an opening price, stocks beat SPY by 38.12 basis points on day one.
Of that, 30.48 came overnight and 7.64 during the session (Figure 4).
The overnight share of about 80% describes individual entries. It cannot apportion the portfolio's alpha loss.
Table IV omits gross next-open alpha and Table VI gives no next-open turnover.

**The two closes allow a closer comparison.** Before costs, alpha falls from 18.43% to 5.40%, a 13.03-point drop.
Costs remove 7.96 points at the first close and 7.93 at the next. The net gap therefore narrows to 13.00 points.
Annual purchases and sales total 79.49 times equity at the first close (Table VI).
At 20 basis points even that close yields only 2.51% alpha (p = 0.498).

**The forward test changes the eligible reports.** The later deadline can admit more scores.
The higher next-open return over six months cannot isolate a benefit from waiting. None of the three alpha estimates reaches significance.

## Use in this repo

For a score first available at today's close, the [harness](../soundness.md) fills at tomorrow's close.
That misses both parts of the first day's gain. Table IV gives no evidence of positive net alpha there.
It does not rule out slower signals or prove that intraday trading would succeed.
As in the [execution review](llm-trading-execution-realism.md), record both report arrival and score completion before choosing a fill.
Compare identical eligible scores across fills to isolate delay.

[OpenAI](https://developers.openai.com/api/docs/models/gpt-4o-mini) lists a 1 October 2023 knowledge cutoff for GPT-4o mini.
The authors give no exact snapshot. Table V starts a separate period in November 2023, before the model's July 2024 release.
Even the later archive dates cannot establish when scores were ready.
The [lookahead test](llm-lookahead-test.md) and [survey issue #2538](https://github.com/8W9aG/open-familyoffice/issues/2538) distinguish model memory from feed timing.
Pin the snapshot, test after release and require both timestamps. Only the final six months supply real-time score records here.

**For the maintainer.** No change to the decision rule. The paper supplies no public report feed for a replay.
