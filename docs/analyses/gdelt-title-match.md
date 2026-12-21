# What a match on the page title adds to the `gdelt` series (#3447)

The `gdelt` series counts an article for a ticker when one of its organisations is the ticker's name or an alias. GDELT's extractor gives the organisations. The extractor rarely gives some one-word brands as an organisation, such as Amazon or Uber. So the emotion and attention rules see almost no news for these tickers (#3425). The issue proposes to also count an article when its page title holds the name as a word. This page measures, on a sample, how many articles that adds and how many of them are false matches. It changes no series.

## Method

`scripts/gdelt_title_sample.py` ran on 2026-12-21. It read 100 GKG batches, 85 hours apart, from 2026-01-03 00:00 to 2026-12-19 15:00 UTC. That step is 3.5 days, so the hour of the day turns round through the sample. GDELT skipped no batch, and the batches held 105,999 articles. For each article and each equity ticker, the script asks two things. Does an organisation match, as `gdelt.bars` matches it? Does the page title (`<PAGE_TITLE>` in `V2ExtrasXML`) match? The script cleans the title with `gdelt.clean`, and a name matches when the cleaned title holds its words as whole words. Each line of `gdelt-title-match.jsonl` holds a batch or a ticker's counts.

For 16 tickers, the agent that ran the study read up to 25 articles that only the title matches, one by one. These are the six tickers of the issue, and META. The others are tickers whose one-word name is also a common word. The articles to label are the first by a hash of the URL, so the choice does not depend on the time. Each label says whether the title's name means the company, its products or its stores. `gdelt-title-match-labels.jsonl` holds each label with a note. A label does not say whether the news can move the price. A crash of a Tesla car is about Tesla in this sense.

## Result

In the table, "now" is the articles that the organisations match, with or without the title. "Title only" is the articles that only the title matches. The precision is the share of the labelled title-only articles that are about the company, with its 95% Wilson interval. "True added" is the title-only count times the precision.

| ticker | name in the title | now | title only | precision | interval | true added |
|---|---|---:|---:|---:|---|---:|
| AMZN | amazon | 0 | 316 | 23/25 | 0.75–0.98 | 291 |
| AAPL | apple | 32 | 231 | 23/25 | 0.75–0.98 | 213 |
| TSLA | tesla | 27 | 97 | 25/25 | 0.87–1.00 | 97 |
| UBER | uber | 7 | 43 | 24/25 | 0.80–0.99 | 41 |
| NKE | nike | 8 | 15 | 15/15 | 0.80–1.00 | 15 |
| CSCO | cisco | 0 | 9 | 9/9 | 0.70–1.00 | 9 |
| META | meta | 2,123 | 66 | 24/25 | 0.80–0.99 | 63 |
| SPINCO-1564708 | news | 26 | 4,257 | 0/25 | 0.00–0.13 | 0 |
| MMM | m | 5 | 433 | 1/25 | 0.01–0.20 | 17 |
| TGT | target | 0 | 310 | 1/25 | 0.01–0.20 | 12 |
| SO | southern | 3 | 237 | 0/25 | 0.00–0.13 | 0 |
| V | visa | 169 | 72 | 0/25 | 0.00–0.13 | 0 |
| DOW | dow | 4 | 48 | 2/25 | 0.02–0.25 | 4 |
| HIG | hartford | 0 | 26 | 1/25 | 0.01–0.20 | 1 |
| SPINCO-1944013 | crane | 1 | 19 | 0/19 | 0.00–0.17 | 0 |
| BKNG | booking | 0 | 15 | 1/15 | 0.01–0.30 | 1 |

Over all 182 tickers that either rule matched, the organisations match 11,645 articles, and the title alone adds 6,786. The title alone adds more than the organisations find for 52 tickers. Most of the 6,786 come from the common-word names below the line.

## What it shows

- **For the issue's six brands, the title finds the news that the organisations miss.** Amazon goes from no article in the sample to about 291, and Apple from 32 to about 245. Uber's 7 articles become about 48. At least 92% of each brand's labelled matches are about the company. The few false ones are the Amazon rainforest, apple sauce, a teachers' "Apple Award", and "uber" used as an adjective.
- **For a name that is a common word, the title adds almost only noise.** "News" adds 4,257 articles, and none of the 25 labelled ones is about News Corp: most are an outlet's name, such as "P.M. News". The same holds for "target", "visa", "southern", "crane" and "booking". It also holds for "Hartford" (the city and the Hartford Courant), "Dow" (the Dow Jones index) and "m" (a stray letter in "I'm" or "M&S"). The intervals put the precision of each of these below 0.30.
- **So the title can count only for names that are chosen one by one.** A rule that counts every name in the title would make the series of these tickers mostly noise. Of the labelled names, each that clears 0.9 is a brand name that is not a common word.
- **A brand that the organisations already find gains little.** META gains 63 on 2,123, and its precision is high, so the title changes its series by about 3%.

## Limits

- The sample is 100 batches, about 0.15% of a year's batches. A ticker with few articles, such as CSCO with 9, has a wide interval.
- One labeller, the AI agent that ran the study (Claude Opus 5.5), labelled the articles from the title alone. No person checked the labels. It read the URL or the full title only where the title was unclear, in four cases.
- The labels ask whether the name means the company, not whether the article is news that can move its price. A crash of a Tesla car counts as about Tesla.
- The study labelled only 16 of the 182 tickers. Other names that are common words, such as "apa", "nov" (the month), "lowe" or "campbell", were not labelled. Each name needs its own check before its title matches count.
- Syndicated stories count once for each URL, in this study and in the series.
