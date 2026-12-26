# How GDELT names Bank of America, T-Mobile, Cognizant, Booking, SLB and AES (#4316)

The `gdelt` series held almost no news for six large companies. BKNG had 10 mentions from January 2023 to December 2026, and CTSH had 8. CCFinance, a news archive that links articles to companies, has 2,216 and 1,870 articles for them (`ccfinance.md`). This page finds the names that GDELT gives each company, and measures on a sample how often each name means the company. A name goes in the registry only with a precision of at least 0.9 (`registry/README.md`).

## Method

The sample is 12 weeks of GKG batches, drawn at random from January 2023 to December 2026: 8,062 batches. For each article, a filter looked at the organisations and at the page title (`<PAGE_TITLE>`). It kept each article with a candidate name. On 47 other batches, the kept articles gave exactly the same bars as `gdelt.bars` on every article.

For each candidate name, the articles to label are the first by a hash of the URL. So the choice does not depend on the time. The label asks if the name means the company, as `gdelt-title-match.md` does. A name in the title was labelled from the title. The names `priceline` and `cognizant technology` were labelled from the title too. For the other organisations, the article's page was read, and only the articles whose text shows the name have a label. `gdelt-company-names-labels.jsonl` holds each label.

## Result

"Articles" is the count in the 12 weeks. The interval is the 95% Wilson interval.

| ticker | name | where | articles | precision | interval | in the registry |
|---|---|---|---:|---:|---|---|
| BAC | `bank of america` | title | 1,790 | 25/25 | 0.87–1.00 | yes |
| BAC | `bofa` | title | 519 | 25/25 | 0.87–1.00 | yes |
| BAC | `america corp`, `america corporation`, `america co` | organisation, exact | 3,666 | 40/40 | 0.91–1.00 | yes |
| BAC | `merrill lynch` | organisation | 635 | 11/22 | 0.31–0.69 | no |
| TMUS | `t mobile` | title | 1,124 | 25/25 | 0.87–1.00 | yes |
| TMUS | `t mobile` | organisation | 71 | 25/25 | 0.87–1.00 | yes |
| TMUS | `tmobile` | organisation | 99 | 25/25 | 0.87–1.00 | yes |
| CTSH | `cognizant technology solutions` | organisation | 281 | 25/25 | 0.87–1.00 | yes |
| CTSH | `cognizant technology` | organisation | 11 | 11/11 | 0.74–1.00 | yes |
| CTSH | `cognizant` | title | 385 | 21/25 | 0.65–0.94 | no |
| BKNG | `priceline` | organisation | 265 | 25/25 | 0.87–1.00 | yes |
| BKNG | `booking com` | title | 264 | 25/25 | 0.87–1.00 | yes |
| SLB | `slb` | title | 250 | 24/25 | 0.80–0.99 | yes |
| SLB | `schlumberger` | title | 227 | 25/25 | 0.87–1.00 | yes |
| SLB | `schlumberger` | organisation | 531 | 115/127 | 0.84–0.95 | yes |
| AES | `aes` | title | 294 | 16/25 | 0.45–0.80 | no |

The count of the exact names is the sum of the three, and one article can hold two of them.

With these names, the sample has this many articles for each ticker:

| ticker | before | with the new names |
|---|---:|---:|
| BAC | 60 | 4,974 |
| TMUS | 4 | 1,285 |
| CTSH | 0 | 291 |
| BKNG | 0 | 528 |
| SLB | 5 | 765 |
| AES | 0 | 0 |

## What it shows

- **GDELT cuts some names.** It writes "Bank of America Corp" as `america corp`, and "T-Mobile US, Inc." as `us inc`. So a full legal name in the registry finds almost nothing.
- **For Bank of America, the legal suffix carries the meaning.** `gdelt.clean` drops it, so `america corp` and `america inc` both become `america`. But `america inc` is Subaru of America, Aniplex of America and others. So BAC has `exact_aliases`, which match an organisation before the suffix is dropped. They double its articles.
- **AES stays thin.** GDELT did not give the company as an organisation in the sample. In titles, `aes` is also the Audio Engineering Society, a kind of ceramic fibre and an engineering company. So AES has no new name.
- **`us inc` is left out.** It is T-Mobile US in most articles, but the title finds most of these. It adds 113 articles in 12 weeks, and some of them are other companies, such as "Habits With Us, Inc".
- **Units with their own names are left out,** as in #3425: BofA Securities, BofA Global Research, AES Ohio and AES Indiana.
- **`merrill lynch` is left out.** Half of the labelled articles are about a past job there, or about its history before Bank of America bought it in 2009.

## The back-fill

On 2026-12-26, a pass read GDELT's archive again from January 2023: 137,898 batches, with 1,857 that GDELT's archive does not have. The five series on the Modal Volume have the new counts as later lines, and every old line stays. In the 16 batches that both the pass and the hourly tick read with the new names, the bars are equal. This is a weak test, because the 16 batches hold only one bar. The table gives the mentions up to 2026-12-26 15:45 UTC.

| ticker | mentions before | mentions after |
|---|---:|---:|
| BAC | 1,444 | 93,316 |
| TMUS | 36 | 19,007 |
| CTSH | 8 | 4,141 |
| BKNG | 10 | 6,332 |
| SLB | 47 | 11,712 |

The 21 strategies on the basket `sp100-gdelt` ran again on the new series, and all of them stay rejected.

## Limits

- One labeller, the AI agent that ran the study (Claude Opus 5.6), gave the labels. No person checked them.
- Many pages no longer open. For the exact names, only 45 of 330 articles gave a text with the name, and most of the others did not open. All 45 are about the bank, and the first 40 are in the labels. An article that is gone can differ from one that is not.
- `schlumberger` as an organisation passes narrowly. The false ones are mostly the jewellery designer Jean Schlumberger. Its interval goes below 0.9.
- An article counts when the name means the company, also if the article is about something else. A price target from Bank of America on another stock counts for BAC. The same holds for the other banks in the dataset.
- Many articles are copies of one text. For example, 11 of the 25 labels of the organisation `t mobile` and 15 of the 25 of `tmobile` are about Starlink after two hurricanes in 2024. So the labels hold less evidence than their number says.
