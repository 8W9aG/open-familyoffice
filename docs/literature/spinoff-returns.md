# Restructuring through Spinoffs

**Citation.** Patrick J. Cusatis (Lehman Brothers), James A. Miles and J. Randall Woolridge (Pennsylvania State University). "Restructuring through spinoffs: The stock market evidence". *Journal of Financial Economics* 33(3), June 1993, pp. 293–311. [doi.org/10.1016/0304-405X(93)90009-Z](https://doi.org/10.1016/0304-405X(93)90009-Z). Received June 1991, final version November 1992. Woolridge's funding came from a Goldman, Sachs & Co. and Frank P. Smeal fellowship. The issue's citation is correct. The running head gives a second title, "Creating value through spinoffs".

**Status.** **Planned.** #425 lists spin-offs among its candidate strategies, and #803 builds the dated spin-off events that a test needs. Greenblatt's spin-off advice cites this study (`stock-market-genius.md`). No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the published PDF, 19 pages, which the maintainer supplied on the issue. The publisher sells it to subscribers only. I read all of it with `pdftotext`, with Tables 1 to 8, and checked Table 4 against the page image where the text layer was wrong. The paper has no figures. Section 3.2 gives its regression in the text, with no table. The copy is not in the repo.

## Summary

**Claim.** Spun-off firms and their parents earn positive abnormal returns for up to three years after a tax-free spin-off. The excess comes from the firms that are taken over afterwards. So spin-offs create value mostly by making a business easy for a bidder to buy.

**Method.**

- **Sample.** 815 distributions of another firm's stock from 1965 to 1988, from the CCH *Capital Changes Reporter*, Moody's and CRSP. The study keeps 146 pure spin-offs: tax-free under IRC Section 355, voluntary, and with no shares trading before. They come from 141 parents, and 75% fall in the last ten years. 45 list on the NYSE, 12 on the Amex and 89 over the counter.
- **Returns.** Buy-and-hold returns from the first trading day for spincos, and from the ex-date for parents, at 6, 12, 24 and 36 months. Prices come from CRSP, Compustat, S&P and the *Wall Street Journal*.
- **Benchmark.** The study matches each firm with the firm closest to it in market value in its four-digit SIC code, within 25%. Failing that, it matches at the three-, two- or one-digit level. It replaces a matched firm that stops trading. The matched-firm-adjusted return (MFAR) is the mean difference, with a matched-pairs *t*-test.
- **Delisted firms.** "If a firm is delisted or taken over, the longest available return is used to represent the whole period."
- **Takeovers.** The study splits out the firms taken over within three years. Removing the six months before a takeover is the paper's proxy for removing the premium.
- **Combined firm.** The study weights spinco and parent MFARs by their market values at the ex-date. The six months before distribution are market-adjusted with the CRSP equal-weighted index.

**Findings, as the source reports them.** Mean buy-and-hold returns, with *t*-statistics.

| Setting | 12 months | 24 months | 36 months |
| --- | --- | --- | --- |
| Table 3, 146 spincos, raw | 19.9% (3.60) | 52.0% (5.94) | 76.0% (6.23) |
| Table 3, 146 spincos, MFAR | 4.5% (0.58) | 25.0% (2.43) | 33.6% (2.31) |
| Table 4, 131 parents, raw | 23.1% (4.62) | 54.0% (5.42) | 67.2% (6.94) |
| Table 4, 131 parents, MFAR | 12.5% (2.51) | 26.7% (2.55) | 18.1% (1.59) |
| Table 6, 21 spincos taken over, MFAR | 11.8% (0.72) | 61.3% (3.16) | 99.3% (3.55) |
| Table 6, 125 spincos not taken over, MFAR | 3.3% (0.38) | 18.9% (1.64) | 22.5% (1.40) |
| Table 6, all 146 spincos, six months before each takeover removed | 3.1% (0.40) | 20.0% (1.94) | 24.3% (1.71) |
| Table 7, 18 parents taken over, MFAR | 42.8% (2.90) | 56.9% (3.18) | 69.6% (4.49) |
| Table 7, 113 parents not taken over, MFAR | 1.1% (1.49) | 21.8% (1.84) | 9.9% (0.77) |
| Table 8, 100 combinations with no takeover, adjusted | −2.6% (−0.51) | 10.8% (0.98) | 1.9% (0.15) |

| Setting | Number | Value |
| --- | --- | --- |
| Table 5, taken over within three years | spincos against matched firms | 21 against 5 (*t* = 3.29) |
| The same | parents against matched firms | 18 against 7 (*t* = 2.31) |
| Table 5, dropped by NASDAQ | spincos against matched firms | 7 against 10 |
| First 10, 20 and 40 trading days | spinco MFAR | −0.9%, −1.5% and −1.6%, none significant |
| Footnote 14, 107 announcements with daily CRSP prices | two-day market-adjusted return | 2.1% |
| Table 8, spinco and parent combined, six months before distribution to 24 months after | adjusted return | 24.2% (*t* = 2.62) |

The section 3.2 regression of 36-month MFARs on five variables finds only the takeover indicator significant, "at better than the 10% level". The size, relative size, exchange and industry relatedness variables are not.

## Where the claims go beyond the evidence

**The excess is mostly takeovers, not mispricing that a holder can reliably collect.** Without the firms taken over, no spinco or combined MFAR is significant. Bidders took over only 21 of 146 spincos. A test that holds every spinco earns the average, and the average depends on a few large wins.

**The parents' three-year result is not significant.** The parent MFAR is 18.1% at 36 months, with *t* = 1.59. It is significant at 12 and 24 months only. Greenblatt's "more than 6 percent annually" for parents comes from that insignificant number.

**The tests ignore what later work found about long horizons.** Buy-and-hold abnormal returns have a skew, and spin-offs cluster in the 1980s, so their returns move together (`event-study-cross-correlation.md`). A matched-pairs *t*-test assumes neither. The authors mention a RATS regression with significant results, but they don't show it.

**A delisted firm keeps its last return.** The study holds a firm that NASDAQ dropped at its last price, not at what holders got. That flatters the 7 spincos and 3 parents dropped. The same rule holds a firm taken over at the deal price, which is fair.

**Many choices were made once, with no test of their effect.** The authors chose the matching rule, the 25% size band, the six months of premium and the start dates once each. The footnote on the premium says "there is no assurance" that six months removes it.

**One sample, ending in 1988.** The study has 146 firms in one country, mostly small: the mean spinco was worth $106 million. It gives no out-of-sample test. The authors credit Lynch and the business press for the idea. So the press knew of the effect before the authors tested it.

The authors do report the takeover split and the not-significant results in full, which lets a reader see where the effect comes from.

## Use in this repo

**It is the study behind Greenblatt's spin-off advice.** `stock-market-genius.md` quotes "about 10 percent per year" for spincos. That matches 33.6% over three years in Table 3. But Greenblatt credits forced selling by holders who didn't choose the shares. This paper credits takeovers, and finds the first 40 trading days slightly negative, not significant. The two explanations predict different things, so a test can tell them apart.

**Make the explanation testable (#751).** Both stories give a signal that can be dated:

| Story | Signal at the event | Prediction |
| --- | --- | --- |
| Forced selling (Greenblatt) | spinco small against the parent, parent in the S&P 500 and spinco not | weak first months, then recovery, for spincos not taken over too |
| Takeover (this paper) | none at entry, since the takeover comes later | excess only in firms taken over, in years 2 and 3 |

A rule can only use the first row's signals, since a later takeover is not known at entry. The paper found size and relative size not significant, but in one small sample. A language model could read the Form 10 for a third signal: does the filing read like a business prepared for sale? The filing must date after the model's training cutoff (#419, #420, #568).

**The data a test needs.** `sec-edgar` doesn't read spin-offs yet. #803 adds the Form 10 and the distribution date as dated events. Prices are the gap: `open_familyoffice/data/markets/actions.py` notes that Yahoo Finance "misses spin-offs, mergers, symbol changes and delistings". A spinco taken over disappears from Yahoo, so a test on it loses the firms that this paper finds earn the excess. It also loses those dropped for failure. A test needs delisting returns, or it should say that it can't measure the effect.

**The design to copy, and what to change.** From the first trading day for three years, against size- and industry-matched firms, as here. Then add what the paper lacks. Use a test that allows for skew and calendar clustering, such as calendar-time portfolios (`event-studies.md`). Take every delisting at its real exit price.

**Has it lasted?** The study's sample ends in 1988, and Greenblatt's book spread the idea in 1997. `post-publication-decay.md` expects a published anomaly to shrink. The repo has no review of a later spin-off study. A test from 1997 onward, on #803's events, is also the test of decay.

**Every choice is a trial.** The entry date (announcement, Form 10, first trade) and the holding period (6 to 36 months) are trials in the ledger (#7). So are spinco or parent or both, the benchmark, the size cut and any premium adjustment.
