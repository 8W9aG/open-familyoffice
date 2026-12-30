# LunarCrush: social data for crypto and stocks

**Citation.** LunarCrush. Social data for crypto, stocks and other topics, from posts on X, Reddit, YouTube, TikTok, Instagram and the news. Site: [lunarcrush.com](https://lunarcrush.com/). API v4: [lunarcrush.com/developers](https://lunarcrush.com/en/developers), base `https://lunarcrush.com/api4`, with a Bearer key. Pricing: [lunarcrush.com/pricing](https://lunarcrush.com/pricing). A commercial product, with no paper, no venue and no published method. Its pages and prices change, so this page records them as read on 2026-11-28. **A mismatch:** the pricing page lists no free plan. The developer hub's table of rate limits has a "Free" row, at 10 requests a minute.

**Status.** **Planned.** The dependency graph (#187) could take attention and sentiment series from it. It is a paid source, so #6 asks for the maintainer's decision first, and nothing is bought or wired in. No code in the repo uses it.

**Read.** Read on 2026-11-28 through a web-fetch subagent. It read the text of these pages: the home page, pricing, the FAQ hub, about and crypto social listening. It also read the API product page, the developer hub, the data page and a blog post of 5 January 2026, "What is social intelligence". **Not read:**

- The API's endpoint reference pages rendered only a placeholder, so the fields and parameters of the time series are unverified.
- The terms of service and the privacy policy returned only their titles, and `/api-terms` returned 404. So this page has not checked anything about the terms.
- The subagent found no academic paper that uses LunarCrush. It read the studies of social data and crypto below from their arXiv abstracts only.

## Summary

**Claim.** LunarCrush reads "every public post across six networks and the news" and scores each one. It sells the totals per coin, stock or topic as series, "hour by hour, since 2020", with "<60s from post to API".

**Method.** The metrics, in the site's words:

- **Mentions:** "How many posts talk about a topic."
- **Engagements:** "Every interaction a post collects, followed over time." The blog lists "likes, comments, shares, retweets".
- **Creators:** "How many people are posting about it."
- **Sentiment:** "The tone of the conversation around a topic, weighted by engagement, reported from 0 to 100%." The blog says instead that it "measures the ratio of positive to negative social posts". The classifier isn't named.
- **Social dominance:** "the percentage of total conversation this asset commands".
- **Galaxy Score:** "A 0–100 read on the health and momentum of a coin or stock". The blog says that it combines "social activity, sentiment, engagement quality, and market performance". The site publishes no weights.
- **AltRank:** "Our ranking of combined social and market momentum", which "weighs how much people talk about an asset against how big it is".
- **Spam:** each post is "checked for spam, before it reaches a number". The site gives no method.
- **Coverage:** "More than 5,500 coins" and "more than 15,500" stocks and ETFs, from "100M+ posts a day".

**Findings, as the source reports them.** The plans (pricing page).

| Plan | Price per month, billed monthly | Requests per day, and per minute |
| --- | --- | --- |
| Light | $90 | 2,000 and 10 |
| Medium | $300 | 20,000 and 100 |
| Heavy | $900 | 100,000 and 500 |
| Enterprise | by quote | by quote |

Every plan has "All 37 endpoints" and "Historical social data since 2020". The site says that "Requests over the limit return a rate-limit error (429) and are not billed". It adds that "Limits are shared across the API, MCP, and CLI". On commercial use, the pricing FAQ says "Yes, but within the limits of your selected plan".

**Independent evidence.** These studies use other social data, not LunarCrush's. The subagent read their abstracts only:

| Study | Data | Result, as the abstract states it |
| --- | --- | --- |
| Garcia & Schweitzer (2015), *Royal Society Open Science* | Bitcoin tweets over "more than 3 years" | "increases in opinion polarization and exchange volume precede rising Bitcoin prices" |
| D'Amario & Ciganovic (2022), arXiv:2210.00883 | Twitter, Reddit and Google Trends, 10 coins, daily, 2018–2022 | direction right "more than 50% of the time", and no Granger causality from sentiment to returns (reviewed in `lasso-var-crypto-sentiment.md`) |
| Jeleskovic & Mackay (2024), arXiv:2401.00603 | tweets of coins' foundations, 15-minute windows | sentiment has "no discernible impact", and the strategy's gains "are not statistically significant" |

## Where the claims go beyond the evidence

**The history is revised, by a user's account.** Added on 2026-12-30. Sanders, who uses the paid API, writes that LunarCrush "reprocesses historical time series (their Changes endpoint documents this)" (`lunarcrush-social-spikes.md`, #4980). The endpoint itself hasn't been read.

**"Point in time" isn't defined.** The product page calls the history "point in time". No page says whether a past value is as first computed, or recomputed with today's classifiers, spam filter and coverage. No documented field gives the time a value became known.

**Engagements grow after the hour they belong to.** An engagement count is "followed over time", so a post's likes and shares keep adding to its hour for days. A past hour's engagements as served today are larger than they were at the end of that hour. Any metric weighted by engagement, sentiment included, has the same problem.

**The composite scores contain the price.** The Galaxy Score includes "market performance", and AltRank weighs talk "against how big it is". A strategy that trades on them trades partly on the price's own past, with unpublished weights.

**The site claims spam filtering and coverage, but doesn't show them.** "Checked for spam" has no method, no error rate and no history of changes. No page mentions X's change to its API access in 2023, or how a lost source shows in the series.

**The site doesn't state its survivorship.** No page says whether dead or delisted coins stay in the history. "Every tracked coin" doesn't say what tracked means.

**The evidence that social data predicts returns disagrees.** The studies above disagree on whether attention leads price, and none uses LunarCrush. Since this review, two public tests of LunarCrush's own data were read, on 2026-12-30. One finds no effect on 4,063 stocks, and a relative one on coins (`lunarcrush-social-spikes.md`). The other's files show no gain over its own baseline (`lunarcrush-breakout-scanner.md`). The positive results come from abstracts that this page couldn't check for tests out of sample or costs.

**Credit.** The site publishes its prices and rate limits plainly, and says that refused requests are not billed. Its raw counts (mentions, creators) are simpler to reason about than its scores.

## Use in this repo

**Only collected data is point-in-time.** `Store.record` stamps each value with `seen_at`, and `known_lines` reads a series as it was known then (#295, #302). So the hourly tick could record LunarCrush's values from the day collection starts, and a backtest could trust that span. History from before collection is as served today, with engagements grown and filters changed. A backfilled LunarCrush series must have no back-fill delay in `fetchers.BACKFILL`, because no delay makes recomputed values true to their time. The harness should start a test only from the first collected value.

**Use the raw counts, not the scores.** Mentions and creators are counts of posts and accounts, with no price in them. The Galaxy Score and AltRank mix in the price with unknown weights. A graph edge from either to a return would be partly a link from price to price. #187 should take mentions, creators and social dominance, and leave the scores out.

**Engagement-weighted series need a fixed age.** A series of each hour's engagements as known at a fixed age, such as 24 hours, would be comparable across hours. That needs the tick to record each hour's value more than once. The cost is in the next point.

**The rate limit sets the number of topics.** One request per topic each hour is 24 a day. The Light plan's 2,000 requests a day allow about 83 topics. Its limit of 10 a minute makes the tick spread its requests over the hour. The Medium plan allows about 833. A first graph of 33 series (`economic-causality.md`) fits in Light, with room to record each hour twice.

**Bots and dead coins.** Social volume in crypto is as easy to fake as trading volume (`crypto-wash-trading.md`), and LunarCrush's filter is not described. Dead coins may be missing (`crypto-survivorship-bias.md`, #231). A dataset entry would need `survivorship: unknown`, and its description should say that no one has checked the spam filter.

**Cause, not only prediction.** The studies disagree on whether attention leads price or follows it. For #187, an edge from attention to returns needs the tests of `pcmci.md`, and a check in the reverse direction. Attention that follows price is a predictive edge at best (`economic-causality.md`).

**The terms are unread.** Storing values, and showing derived results on the public site (#236), both depend on terms that this page couldn't read. Read them before any purchase.

**A question for the maintainer.** The options:

1. Skip it for now. #187 has no graph yet, and the free series (FRED, Yahoo) come first.
2. A trial of the Light plan for one month, at $90, if the terms allow storage. The tick records about 33 topics hourly, and the trial shows whether the counts are stable and the API reliable. The data collected stays point-in-time.
3. Buy the Light plan and keep collecting, so the point-in-time history grows from now.

The second option is the cheapest way to learn. But no history becomes trustworthy except by collecting it, so the value of the data grows only with time paid.
