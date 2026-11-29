# You Can Be a Stock Market Genius

**Citation.** Joel Greenblatt (Gotham Capital). *You Can Be a Stock Market Genius (Even If You're Not Too Smart): Uncover the Secret Hiding Places of Stock Market Profits*. Simon & Schuster, 1997, ISBN 0-684-83213-5. Read in the First Fireside Edition, 1999, ISBN 0-684-84007-3. The worked examples are the author's own trades at Gotham Capital. An appendix gives Gotham's returns.

**Status.** **Planned.** #425 lists "Spin-offs after their Form 10 filing" among its candidate strategies, and #803 builds the dated spin-off events it needs. `spinoff-returns.md` reviews the study of spin-off returns that the book rests on. No code in the repo uses the book yet.

**Read.** Read on 2026-11-29 from the 1999 paperback, 172 pages, which the maintainer supplied on the issue. Two subagents read all 8 chapters, the appendix and the glossary with `pdftotext`. I checked the key numbers and quotes against the text myself. The copy is not in the repo.

## Summary

**Claim.** Special situations are corporate events that force some holders to sell for reasons that have nothing to do with value. Spin-offs, merger securities, stocks after bankruptcy, restructurings and recapitalisations are examples. An individual who reads the filings can buy what the forced sellers dump, and should hold few positions.

**Method.** A practitioner's book of worked examples, each one of the author's own trades.

- **Spin-offs** (chapter 3). Holders of the parent receive spinco shares they did not choose, and sell them. Institutions sell a spinco that is too small, or outside their index. Look first at the Form 10 for insiders' stakes and incentive plans ("for me, the most important area"), and for debt moved to the spinco.
- **Merger securities** (chapter 4). Bonds, preferreds, warrants and rights paid as deal consideration are sold "without regard to the investment merits". Risk arbitrage on announced deals is not worth it, in his view.
- **Stocks after bankruptcy** (chapter 5). Avoid the common stock of a company in Chapter 11. Consider the new stock of a company that emerges, which its former creditors sell.
- **Restructurings and recapitalisations** (chapters 5 and 6). A large sale or closure reveals the value of the rest. A recapitalisation leaves a leveraged stub.
- **Options around events** (chapter 6). Option prices use past volatility and ignore scheduled events, so calls that expire weeks after a spin-off can be cheap.
- **Few positions** (chapter 2). "After purchasing six or eight stocks in different industries" the benefit of more names is small.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Spin-offs, 25 years to 1988 (Cusatis, Miles and Woolridge, 1993, as cited) | spincos against industry peers and the S&P 500, first three years | "about 10 percent per year" |
| The same | parents against their industry | "more than 6 percent annually" |
| New stocks after bankruptcy, 1980–1993 (Altman et al., 1996 working paper, as cited) | against market indices, first 200 trading days | "over 20 percent" |
| Host Marriott, spun off September 1993 | price within four months | "nearly tripled" |
| Strattec, spun off from Briggs & Stratton, February 1995 | gain | "50 percent plus" in under eight months |
| Gotham Capital, nine months of 1985 to 1994 (appendix, after expenses, before the partners' incentive allocation) | $1 grew to | $51.97, about 50% a year |

## Where the claims go beyond the evidence

**Every example is a winner chosen after the fact.** The book gives no count of the situations screened or of the losses, apart from two broken arbitrage deals used to argue against arbitrage. Returns are measured to convenient points: "nearly tripled within four months".

**The studies are cited, not shown.** The spin-off figure comes from one study of 25 years ending in 1988, against industry peers. The footnote misspells its first author. The post-bankruptcy figure comes from a working paper, and the author warns that much of it is in small stocks that large investors cannot buy.

**Gotham's record is not a test of the rules.** It is one fund, gross of the partners' share, and it mixes all the situations with the author's judgement. It cannot say which rule earned what.

**The edges may have faded.** The author says arbitrage spreads have narrowed and recapitalisations have gone out of fashion. The study periods end in 1988 and 1993 (`post-publication-decay.md`).

The author states his limits plainly. Two of his best trades were "a little lucky", and "most of the time … you'll still come up dry".

## Use in this repo

**Make it testable, as #751 asks.** Most of the situations are events with a filing date in EDGAR, so a rule can run on them point in time:

| Situation | Event and date | Mechanical signal | Judgement left |
| --- | --- | --- | --- |
| Spin-off | first Form 10-12B or 10-12G, distribution date (8-K) | size against the parent, parent in the S&P 500 and spinco not, share reserved for incentive plans, debt moved | whether the spinco is a good business, read from the Form 10 |
| Stock after bankruptcy | plan confirmation (8-K Item 1.03), first trading day | new stock issued to creditors, small size | whether the business was only overleveraged |
| Merger securities | the merger proxy (DEFM14A or S-4), the close | consideration includes a security other than cash or common stock | valuing the security, whose prices are rarely in the data |
| Self-tender | the tender offer (SC TO-I) | large tender, insiders not tendering | none much |
| Options around a spin-off | the distribution date | calls expiring weeks after it, on optionsDX | none much |

The parts that need reading can go to a language model given only the filing as filed (#568), tested after its training cutoff (#419, #420). That tests the reading, not Greenblatt.

**What the repo has, and what it lacks.** `sec-edgar` reads completed acquisitions, changes in control and delistings, but "doesn't read … spin-offs, which need the filings' text". #803 adds spin-offs as dated events. Merger securities and warrants mostly lack price data.

**The test the book makes possible.** The spin-off rule is fixed in the book, so a test from 1997 on has little look-ahead in the choice of rule. It should keep delisted spincos, and compare with the study's own design (`spinoff-returns.md`): from the distribution date, for three years, against peers.

**Every choice is a trial.** The entry date (announcement, Form 10, distribution) and the holding period (months to three years) are trials in the ledger (#7). So are spinco or parent or both, the size and incentive thresholds, the benchmark and the number of names.
