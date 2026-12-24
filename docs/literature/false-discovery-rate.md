# Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing

**Citation.** Yoav Benjamini and Yosef Hochberg (Tel Aviv University). "Controlling the false discovery rate: a practical and powerful approach to multiple testing". *Journal of the Royal Statistical Society: Series B (Methodological)* 57(1), 1995, pp. 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x). The journal details come from Crossref. The authors' copy is on [Benjamini's page](http://www.math.tau.ac.il/~ybenja/MyPapers/benjamini_hochberg1995.pdf), as a scan of the JSTOR copy. No code or data.

**Status.** **Used.** `haircut.bh` (`open_familyoffice/evaluation/stats/haircut.py`) implements the procedure, and the dependency graph's search uses it for the q-values of its tests (`open_familyoffice/graph/graph.py`, `open_familyoffice/graph/graphs.py`). The graph's paper cites it (#431).

**Read.** Read on 2026-11-29 from the authors' copy, 13 pages, a scan with no text layer. I read it by OCR (Tesseract) and read all of it: Sections 1 to 5 and Appendix A, the proof. OCR garbles some formulas, so I read the procedure's inequality from its context and the paper's later description of it. I didn't see Figure 1 as a figure, only its axis labels.

## Summary

**Claim.** When many hypotheses are tested, controlling the false discovery rate, the expected share of false rejections among all rejections, is often the right goal. It is less strict than controlling the familywise error rate, the chance of any false rejection. A simple step procedure controls it for independent test statistics, and has much more power than Bonferroni-type procedures.

**Method.**

- **The rate.** With $V$ false rejections out of $R$ rejections, the false discovery rate is $E[V/R]$, taken as 0 when $R = 0$. When every null is true, it equals the familywise error rate. Otherwise it is smaller.
- **The procedure.** Order the $m$ p-values, $p_{(1)} \le \dots \le p_{(m)}$. Let $k$ be the largest $i$ with $p_{(i)} \le \frac{i}{m} q^*$. Reject the hypotheses of $p_{(1)}$ to $p_{(k)}$.
- **Theorem 1.** "For independent test statistics and for any configuration of false null hypotheses, the above procedure controls the FDR at $q^*$." The proof shows $E[Q] \le \frac{m_0}{m} q^*$, where $m_0$ is the number of true nulls.
- **Simulation.** $m$ = 4 to 64 independent normal means, tested by z-tests at $q^* = \alpha = 0.05$. A quarter to all of them false, at four distances from zero, 20,000 repetitions. The procedure is compared with Bonferroni and Hochberg's (1988) method.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Theorem 1 | condition | independent test statistics |
| The same | bound on the false discovery rate | $\frac{m_0}{m} q^*$, so at most $q^*$ |
| Simulation | standard error of the power | about 0.0008 to 0.0016 |
| 32 hypotheses, none true | power, Bonferroni and the procedure | 0.42 and 0.65 |
| 4 hypotheses, half true | power, Bonferroni and the procedure | 0.62 and 0.70 |
| Every configuration | power against Bonferroni and Hochberg | "uniformly larger" |

## Where the claims go beyond the evidence

**The proof needs independence among the true nulls.** Theorem 1 is for "independent test statistics". The authors add that "the independence of the test statistics corresponding to the false null hypotheses is not needed". The paper says nothing about dependent tests beyond that. Later work by Benjamini and Yekutieli (2001) extends it to positive dependence, and gives a version for any dependence. I haven't read that paper, so this page relies on the 1995 paper alone for the theorem.

**The simulation is one setting.** The power gains are for independent normal means and z-tests. They show the procedure's advantage grows with the number of false nulls and with $m$, but not how it does under dependence.

**The paper calls it a step-down procedure.** It describes both its procedure and Hochberg's as "step-down procedures, which start by comparing $p_{(m)}$". Later usage calls this step-up, since it starts from the largest p-value. The procedure is the same either way.

**Credit.** The proof is complete and short, the simulation reports its standard errors, and the authors say plainly which independence the proof needs.

## Use in this repo

**`haircut.bh` matches the procedure.** It gives each test an adjusted value, $q_{(i)} = \min_{j \ge i} \frac{m\, p_{(j)}}{j}$. A test is rejected at $q^*$ when its adjusted value is at most $q^*$. That rejects exactly the hypotheses up to the paper's $k$, so the two agree. Its docstring says the method "assumes the tests are independent or positively dependent". The positive-dependence part is Benjamini and Yekutieli's result, not this paper's.

**Dependent tests in the graph (#431, #187).** The graph's tests share series, lags and dates, so they aren't independent. This paper doesn't cover that case. If the dependence is positive, Benjamini and Yekutieli's 2001 result keeps the control. If not, `haircut.bhy` (the Benjamini–Yekutieli version) is meant to control the rate under any dependence. It costs power: each threshold is divided by $c(m) = \sum_{j=1}^{m} 1/j$, about $\ln m + 0.58$. The graph's paper already states this as a limit. Which correction the graph should use is a choice for the paper's authors, and it would change its results, so this page only records it.

**The trial ledger (#7) and Harvey and Liu.** The false discovery rate is the right target when a search makes many tests and accepts some false discoveries, as the graph does. For a single strategy's verdict, the ledger's deflated Sharpe ratio and `false-and-missed-discoveries.md` (Harvey and Liu) set the haircut. They use the same family of corrections. `haircut.bhy` is the form that Harvey and Liu (2015) write, in `backtesting-haircut-sharpe.md`.
