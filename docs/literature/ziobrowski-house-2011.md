# Abnormal Returns From the Common Stock Investments of Members of the U.S. House of Representatives

**Citation.** Alan J. Ziobrowski (Georgia State University), James W. Boyd (Lindenwood University), Ping Cheng (Florida Atlantic University) and Brigitte J. Ziobrowski (Augusta State University). "Abnormal Returns From the Common Stock Investments of Members of the U.S. House of Representatives." *Business and Politics* 13(1), Article 4, 2011, pp. 1–22. [DOI 10.2202/1469-3569.1308](https://doi.org/10.2202/1469-3569.1308). The journal was then published by Berkeley Electronic Press. Cambridge University Press posted the article online on 20 January 2017 ([page](https://www.cambridge.org/core/journals/business-and-politics/article/abnormal-returns-from-the-common-stock-investments-of-members-of-the-us-house-of-representatives/BC6C6A524BBE96738BB94D37EF0FD1A5)), so its date there is not the publication date. The paper gives no funding note. It releases no code or data.

**Status.** **Planned.** #976 asks whether buying what members of Congress bought, from the day after the report is filed, beats the market. This paper is the earlier evidence that #976 tests. It can't answer #976's question itself, because it dates each trade by the day the member traded.

**Read.** Read on 2026-12-01 in full, all 22 pages, from the PDF that gwern.net mirrors ([2011-ziobrowski.pdf](https://www.gwern.net/doc/economics/2011-ziobrowski.pdf)). I read the pages as images, Tables 1 to 5 included. A web-fetch subagent read the citation and the abstract on Cambridge Core first. The figures quoted below come from the paper's own text and tables.

## Summary

**Claim.** The authors "find that stocks purchased by Members of the U.S. House of Representatives earn statistically significant positive abnormal returns", which suggests an information advantage. The returns are "substantially smaller than those earned by Senators" in the authors' earlier study (Ziobrowski et al., 2004).

**Method.**

- **Data.** The House's annual Financial Disclosure Reports for the 99th to 107th Congresses. The paper uses only odd-numbered years, 1985 to 2001, because the reports for even years leave out the members who left. Trades of spouses and children count. A trade's value is reported only as a range, such as $15,001 to $50,000.
- **Sample.** 10,075 purchases, cut to 8,120 after matching to CRSP and dropping non-common stock and likely IPOs. The sells are 8,294.
- **The event date** is the date of the trade. The reports came out "anywhere from five to 17 months later".
- **Portfolios.** A calendar-time portfolio holds each stock for 255 trading days after its purchase, equal-weighted or trade-weighted. The trade weight is the midpoint of the reported range, with $250,000 for any trade above that.
- **Models.** Monthly excess returns are regressed on the CAPM, and on the Fama–French three factors plus Carhart's momentum. The intercept is the abnormal return.
- **Sub-samples.** Each member's own portfolio, averaged over members. Party, with a nested test. Seniority in three groups, with a nested test.

**Findings, as the source reports them.**

| Setting (buys, 12-month holding, 1985–2001 odd years) | Measure | Value |
| --- | --- | --- |
| Equal-weighted, Table 2 | Market-adjusted return, a month | 0.204% |
| Equal-weighted, Table 2 | CAPM alpha / four-factor alpha | −0.025 / 0.103, neither significant |
| Trade-weighted, Table 2 | Market-adjusted return, a month | 0.546% ("55 basis points … over 6% per year") |
| Trade-weighted, Table 2 | CAPM alpha / four-factor alpha | 0.433 / 0.448, each significant at 5% |
| Trade-weighted sells, Table 2 | Four-factor alpha | 0.431, significant at 5% |
| Each member weighted equally, trade-weighted, Table 3 | Market-adjusted return / four-factor alpha | 0.439 / 0.454, significant at 5% |
| Democrats, trade-weighted, Table 4 | Market-adjusted return / four-factor alpha | 0.726 / 0.620, significant at 2.5% |
| Republicans, trade-weighted, Table 4 | Market-adjusted return / four-factor alpha | 0.179 / 0.166, not significant |
| Under 7 years' service, trade-weighted, Table 5 | Four-factor alpha | 0.607, significant at 2.5% |
| Over 16 years' service, trade-weighted, Table 5 | Four-factor alpha | −0.102, not significant |
| The Senate, 1993–1998 (the 2004 study, as this paper quotes it) | Market-adjusted return, a month | 0.85% (about 10% a year) |

## Where the claims go beyond the evidence

**The headline is a market-adjusted return, not an alpha.** The abstract's 55 basis points a month is the trade-weighted return less the market's. The four-factor alpha is 0.448, and the equal-weighted alphas are near zero and not significant. So the result rests on the trade weights.

**The trade weights are guesses.** Each weight is the midpoint of a wide range, and every trade above $250,000 counts as $250,000. Table 1 shows that 5,995 of the 8,120 purchases were $15,000 or less. A few large trades in the wrong place in their range could move the trade-weighted result.

**No outsider could copy the trades.** The paper dates each trade by its transaction, and the reports came out five to 17 months later. It shows what members earned, not what a reader of the reports could earn. The authors say so in passing ("the reports themselves cannot cause the results").

**No costs.** The returns are before commissions, spreads and taxes, and a 12-month hold of small growth stocks pays them.

**Many tests, and no correction.** The paper reports two weightings, two models, buys and sells, two parties and three seniority groups. It marks significance with stars at 10%, 5%, 2.5% and 0.5%, and it gives no correction for the number of tests. It gives no standard errors, and it doesn't say how the regressions treat overlapping holdings.

**One period, and odd years only.** The sample ends in 2001, before the STOCK Act (2012) and its 45-day reporting rule. The odd years hold "roughly 50%" of the purchases. The authors argue that this half is unbiased, but they give no test of it.

**The explanations come after the results.** The paper offers the Democrats' longer hold on the House, and junior members' "motive", as reasons. These are stories fitted to the results, not tests.

**Credit.** The authors state the data's limits plainly: the reports are unaudited, filled in with varying care, and give only ranges. They also warn that the sell results support any reading, and they draw no conclusion from them.

## Use in this repo

**The repo dates a trade by its filing, which is the test this paper didn't run.** `open_familyoffice/data/filings/congress.py` (#814) reads each Periodic Transaction Report, and a trade is "public only from the day after its report is filed, never from its trade date". So the series in `congress-trades` can test what this paper can't: whether a reader of the reports earns anything. #976 asks that question, after costs.

**The STOCK Act shortens the lag, but doesn't close it.** Members now report within 45 days, against five to 17 months in this sample. Any edge that lasts more than a few weeks after the trade could still show after filing, so #976 can find it, if it exists.

**What #976 should copy from this paper, and what it shouldn't.**

- **Copy:** the calendar-time portfolio, and the four-factor alpha beside the market-adjusted return. Also copy a portfolio that weights each member equally, so a few heavy traders can't carry the result.
- **Don't copy:** the trade-date event, the midpoint weights as the main result, and the uncorrected grid of sub-samples. The project's harness charges costs and deflates the Sharpe ratio for every trial (#7). It would count each weighting and sub-sample as a trial.

**The later papers in the queue test this one.** Eggers and Hainmueller (2013, #954) and Belmont et al. (2022, #955) study later data. This page doesn't report their results, which their own reviews will read. [Ziobrowski et al. (2004)](senate-stock-investments.md) is the Senate study that this paper copies.
