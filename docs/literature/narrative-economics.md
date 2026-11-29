# Narrative Economics

**Citation.** Robert J. Shiller (Yale University, Cowles Foundation, and NBER). "Narrative Economics". NBER Working Paper 23075, January 2017. [nber.org/papers/w23075](https://www.nber.org/papers/w23075). It is the presidential address to the 129th meeting of the American Economic Association, on 7 January 2017. The *American Economic Review* published it in 107(4), 2017, pp. 967–1004. The issue's citation matches the journal version, which I did not read. "The author declares no relevant conflicts of interest." The author has also "disclosed a financial relationship of potential relevance for this research". Its details are on NBER's site.

**Status.** **Planned.** #672 registers the one text measure that the paper cites and that FRED already publishes: the Economic Policy Uncertainty index. The paper proposes no rule that the repo could test, and the repo has no news text yet. No code in the repo uses it.

**Read.** Read on 2026-11-29 from the NBER working paper, 57 pages, extracted with `pdftotext`. The AER version is behind the AEA's paywall. Two subagents read the whole text, one half each, and I checked 17 of their quotes against it. The SIR equations came through as broken math, so I give them in words. The figures came through as captions only, and the text gives none of their values.

## Summary

**Claim.** Popular stories spread like epidemics, and they move spending and investment. Shiller calls their study narrative economics: "the study of the spread and dynamics of popular narratives". Shiller proposes that narratives are large and mostly exogenous shocks to the economy.

**Method.** The address is an argument, not an empirical test.

- **A model:** Kermack and McKendrick's epidemic model, with a contagion rate c and a recovery rate r. The number who retell a story rises and then falls, in a bell shape, before everyone has heard it. Higher c/r gives a bigger epidemic, and higher c a faster one. In the paper's example, with 100 people, a story goes viral, reaching more than half, "when c/r > .014."
- **Counts of words:** the share of articles with a phrase each year, in ProQuest's newspapers, and its share of all words in Google's books (Ngrams). The phrases are "Laffer Curve", four economic theories, "profiteer", "stock market crash" and "Great Depression".
- **History:** narratives around the depression of 1920–21, the Great Depression, the recession of 2007–9, and the election of 2016.
- **Other evidence:** Shiller's own surveys of investors since 1989, and the Economic Policy Uncertainty index of Baker, Bloom and Davis.

**Findings, as the source reports them.**

| Setting | Evidence | What it shows |
| --- | --- | --- |
| "Laffer Curve", newspapers, 1950–2016 | share of articles | a rise from 1977, a peak in 1981, a decline |
| Four economic theories, books | share of words | each hump-shaped. In three, the epidemic "first became visible more than a decade after the model was introduced" |
| "stock market crash", newspapers, 1900–2016 | share of articles | fast epidemics in 1929 and 1987 |
| "Great Recession" | first uses | Roubini used it in late 2006, but it took "until 2009, for the term to catch on and go viral" |
| A survey after the 1987 crash | the share who learned of it that day | 97% |
| The Economic Policy Uncertainty index, 2016 | news word counts | "A huge rise in policy uncertainty in both the U.S. and the U.K." |

The text gives no values for the curves, and the paper fits the model to none of them. It runs no regression and no forecast.

## Where the claims go beyond the evidence

**No test of cause.** Shiller states this: "To my knowledge, there has been no controlled experiment to prove the importance of changing narratives in causing economic fluctuations." The paper also says: "We cannot easily prove that any association between changing narratives and economic outcomes is not all reverse causality". Shiller then argues for a narrative cause of 1920–21 and of the Great Depression anyway, offering only "a possible narrative-based unconventional explanation".

**The paper names every narrative after the fact.** Each example is a story that is famous now. The "Laffer Curve" was "an arbitrary choice among a vast number of narratives", picked because its name maps to one story. A researcher at the time couldn't have known which of many stories would spread. The paper admits it: "Predicting the success of creative works with the public is an extremely difficult task".

**Word counts are a weak measure, as Shiller states.** The paper says that this "is why there are limitations in textual analysis involving word counts or n-gram counts to quantify and study them." A count says how often a phrase appears, not whether people believe it or act on it.

**The model is fitted to nothing.** The paper compares the epidemic curve's shape with the counts by eye. It estimates no c or r for any narrative.

**Asset prices are outside the model, by its own terms.** "Speculative asset prices themselves would not generally be well modeled directly in terms of this model since the model yields smooth-through-time paths." A narrative that spreads slowly would move prices slowly, and smart money would trade that away.

## Use in this repo

**What a narrative signal would need here (point 2).** The paper gives no rule. A rule here would need three things, and the repo has only the start of each:

- **A text source, point in time.** #568 would store the text of SEC filings by section, and `lazy-prices.md` and `loughran-mcdonald-dictionaries.md` use it. Filings are company text, not popular stories. The repo has no news, books or social media. LunarCrush (`lunarcrush.md`) is a paid source of social attention, which waits for the maintainer's decision (#6).
- **A measure.** The paper's own measure is the share of documents with a phrase each period. That is easy to compute point in time, once a source exists. The harder part is choosing the phrase, which the next point is about.
- **A lag.** The epidemic rises over months to years, so the paper implies a slow signal, at the monthly or quarterly horizon (`HORIZONS`).

**Has anyone traded it?** Not in this paper. Its nearest citation is Boudoukh et al. (2013), "Which News Moves Stock Prices: A Textual Analysis", an NBER working paper that the repo hasn't reviewed.

**Look-ahead (point 3).** The narrative must be named from text known at the time, and so must the phrase. Choosing "Great Recession" today and counting it back to 2006 is look-ahead, because no one in 2006 knew it would matter. Two rules follow for a run here:

- **Fix the phrases before the test period**, or find them by a rule that reads only earlier text. Each phrase list tried is a trial in the ledger (#7).
- **No model trained after the period may choose them.** An LLM knows which stories became famous. `gpt-sentiment-lookahead.md` sets the rule: test only on dates after the model's training cut-off. #420 reviews a direct test of that look-ahead.

**What carries over now: the uncertainty index (#672).** The Economic Policy Uncertainty index is a news word count of exactly the kind the paper means. FRED publishes it, so #672 can register it with no new code. Then it can be:

- a node of the dependency graph (#187, `economic-causality.md`).
- a factor for the market conditions (`stress.condition_labels`).
- a `series` input to a strategy rule (#612).

Its known time is its release on FRED. Its authors fixed its phrases, rather than choosing them after the events it measures, so it avoids the look-ahead above.

**LunarCrush and the graph (point 4).** LunarCrush counts social posts and attention for coins and stocks. That is the paper's count of mentions, on social media, in near real time. It would give the graph's sentiment nodes that #187 left for later. It has the same limits as any count: it measures attention, not belief, and its history must be point in time (`lunarcrush.md`). The graph could test, rather than assume, whether attention leads prices or follows them. That is the paper's open question of cause.
