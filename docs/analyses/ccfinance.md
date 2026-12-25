# CCFinance, a news archive linked by CIK: do not register it (#3868)

[CCFinance](https://huggingface.co/datasets/marcusinthesky/CCFinance) (Gawronsky, 2026) holds 14.8 million English news captures from Common Crawl, from 26 August 2016 to 10 April 2026. It links them to US-listed companies by SEC CIK. This page answers the questions of #3868 and decides whether to register it as a dataset.

**Decision: no.** The capture times are sound, and the archive finds news that the `gdelt` series misses. But the links use facts from after the article. The archive also has no links at all for 25 of the 188 companies that left the S&P 500, and it gets no updates. A backtest on it would leave out part of the companies that disappeared, and no paper trade could follow it.

## Method

`scripts/ccfinance_assess.py` read the dates and the links of all 190 files at revision `18e88ee2`, on 2026-12-25. It did not read the embeddings. It reproduces the card's totals: 14,807,287 captures, of which 11,260,839 are usable. An article counts for a company when the capture is usable and the link score is at least 0.5, as on the card. The counts are in `ccfinance.jsonl`.

The agent that ran the study also read 225 links in their text. They come from the first text file of six months: December 2017, October 2018, March 2020, September 2021, May 2023 and November 2024. A hash chose 25 links for each of eight companies, and 25 for any registered company. `ccfinance-labels.jsonl` holds each label. The counts of names in the texts below come from the same six files, by queries that the script does not hold.

## The six questions

### Point in time: the captures pass, the links fail

**`captured` bounds when an article was public.** It is the crawler's own time. It agrees with the time in the name of the archive file: 482 captures come before that time, by 102 seconds at most. Of the usable captures, 88.9% have a publication day equal to the capture's day or one day later, and 9.0% were captured one day after publication. The rest took two to seven days. A test must use `captured`, never `published`.

**Old articles are marked.** In 2017, 79% of the captures came more than seven days after publication, and in 2019, 21%. The `usable` flag leaves them out.

**The links know the future.** The linker learned from the whole archive, as the card says. Three facts show it:

- **CIKs from later years.** The SEC gives CIKs in order. Of the articles captured before 2022, 80,969 are linked to one of 229 CIKs that the SEC issued after September 2022. News on Exxon Mobil from 2016 has the CIK of the holding company that the registry uses from July 2026.
- **Buyers from later years.** Xilinx has no links of its own. Its news from December 2017 on is linked to AMD, which bought it in February 2022.
- **Names from later years.** SanDisk's news from 2016 on is linked to the company that Western Digital spun off in 2025.

### Coverage: good for companies that still trade

The median registered company with a CIK has 540 articles in 2017, 1,224 in 2020 and 470 in 2025. In each full year, at least 151 of the 169 have 50 articles or more.

The sources change over the years, so a count of articles is not comparable between years. Reuters leads in 2018 and 2019, and is not in the first five from 2024 on. Nasdaq.com leads from 2020 on. The archive's usable captures fall from 1.57 million in 2021 to 0.83 million in 2025.

**Against `gdelt`,** from January 2023 to April 2026, over the 138 series that have bars in that span:

| median company | CCFinance | `gdelt` |
|---|---:|---:|
| articles | 3,382 | 14,470 |
| share of days with an article | 78% | 96% |

The median rank correlation of the daily counts is 0.40. `gdelt` finds about four times as many articles for the median company. But CCFinance finds more for 19 companies, and for some of them `gdelt` finds almost nothing:

| ticker | CCFinance | `gdelt` |
|---|---:|---:|
| BAC | 23,891 | 1,104 |
| RTX | 4,240 | 378 |
| TMUS | 3,685 | 36 |
| BKNG | 2,216 | 10 |
| CTSH | 1,870 | 6 |
| BNY | 1,591 | 1 |
| SLB | 1,502 | 34 |
| AES | 675 | 34 |

These are faults of the names that `gdelt` matches, not a lack of news.

### Link quality: high, except where a name means two things

| links read | about the company | 95% interval |
|---|---:|---|
| RTX | 24/25 | 0.80–0.99 |
| Visa | 25/25 | 0.87–1.00 |
| Southern Company | 25/25 | 0.87–1.00 |
| 3M | 25/25 | 0.87–1.00 |
| SanDisk | 25/25 | 0.87–1.00 |
| Target | 23/25 | 0.75–0.98 |
| The Hartford | 22/25 | 0.70–0.96 |
| Dow | 2/25 | 0.02–0.25 |
| any registered company | 24/25 | 0.80–0.99 |

The linker reads names that GDELT handles badly. It finds RTX as "Pratt & Whitney", "Raytheon Technologies" and "Collins Aerospace". Three errors are large:

- **Dow.** Almost every link is to the Dow Jones index.
- **American Tower.** The linked name is most often "Vodafone Idea", an Indian phone company: 1,851 of the 2,232 links under its five most common names.
- **Cheniere Energy.** Its most common linked name is "LNG", its ticker and also the commodity.

### Survivorship: it fails

Of the 500 CIKs in the S&P 500 today, 497 have links. The other three belong to companies that were spun off after the archive's end. But 188 companies left the index from January 2017 to April 2026, and 25 of them (13%) have no link in the year before they left. The other 163 have at least 6 articles in that year, and 198 at the median. So a missing company is not only one with little news.

The gaps are in the early years: 20 of the 25 left from 2017 to 2019, out of 76. They include Celgene, Monsanto, Harman, Staples, Mead Johnson and CA Technologies. The texts name them: 167 texts of the six files hold "Celgene", and 166 hold "Monsanto", with no link to either. United Technologies has no links before it became RTX in 2020. Avon has none, although it traded until January 2020.

Other companies that left are linked while they traded, such as Raytheon, Time Warner, Aetna, Red Hat and Twitter. So the archive is not made of survivors only. Its gaps follow the lists of companies that the linker used, and the archive does not say which companies are missing.

### Licence: derived figures only

The database rights are under ODC-BY 1.0, and the author's annotations under CC BY 4.0. The card says that the copyright in the articles stays with their publishers, and that Common Crawl's terms also apply. So a registered copy would have `publish: derived`.

### Updates: none

The last capture is from 10 April 2026. The files have not changed since the release of November 2026, and the card promises no new ones. So no strategy on this archive could trade on paper.

## What to use it for

- **To repair `gdelt`'s names.** The linked names show which aliases a ticker lacks, such as Pratt & Whitney for RTX (#3855) and BNY Mellon for BNY (#3940). The archive's dates and links do not enter a backtest that way.
- **Not to test a rule.** The gaps and the later knowledge both favour companies that lasted.
- **The texts could still serve.** A study could take the texts and `captured`, and link them itself with the names known on each day. That is a new linker, and no open research question needs it now.

Two things would change the decision: links made with only what was known on the capture's day, and regular updates.

## Limits

- One labeller, the AI agent that ran the study (Claude Opus 5.6), read the 225 links, each with about 90 characters on both sides. No person checked them.
- The test of the companies that left uses the archive's tickers. For each company with no link, the agent also searched the linked names, and found ten under another ticker. The script lists them.
- The labels do not measure the news that the linker missed. The card gives a recall of 70.8% for the names that were extracted.
- `gdelt` counts an article at each URL. CCFinance drops copies. So the two counts differ by more than their coverage.
