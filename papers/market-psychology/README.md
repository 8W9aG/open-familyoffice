# Which Emotions Does Each Stock Bring Out in the News, and Do They Predict Returns?

Behavioural finance argues that strong crowd emotions push stock prices away from fundamental value, creating later reversals or continuation. We test whether per-ticker emotions measured point-in-time from public news predict stock returns on large US equities. Using 3,724,138 fifteen-minute batches from GDELT's Global Knowledge Graph across 132 S&P 100 equities from January 2023 to December 2026 (155,520 ticker-days), we compute daily scores for seven emotions of the NRC taxonomy. They are anger, anticipation, disgust, fear, joy, sadness, and surprise. Trust has no dimension in our GDELT subset. Cross-sectional emotion rankings reflect each firm's industry vocabulary as much as investor mood. Netflix ranks highest on fear, disgust, joy, and surprise through entertainment coverage, Lockheed Martin ranks highest on anger (2.7 times the universe mean), and abnormal Wikipedia attention correlates with news emotions at only 0.015 to 0.053. Before reading any history or return, we registered 14 daily strategies covering seven emotions across 5- and 21-trading-day holding windows, pooled equally across triggered stocks against SPY after Interactive Brokers fees, range-estimated spreads, and UK tax. All 14 strategies are rejected as one family. Every trial records a deflated Sharpe ratio of 0.000 over 14 trials, none passes StepM on alpha at 10% family-wise error, and net annual returns span −49.5% to +6.9% against SPY's +17.7% to +18.8%. Replaying all 14 rules at zero cost against an equal-weight 1/N benchmark of the same 132 stocks separates signal failure from trading costs. Zero of 14 pre-cost trials clear multiple-testing correction, and the five-emotion 21-day gross basket tracks 1/N within 0.3 percentage points over nearly four years (+85.1% against +85.4%). Daily turnover reduces net returns by 11 to 15 percentage points a year at 21 days and 33 to 44 percentage points at 5 days. A date-portfolio event study shows strong reverse causality. Fear jumps follow five-day abnormal stock drops of −31.9 basis points ($t = -3.82$) and sadness jumps follow drops of −27.3 basis points ($t = -3.08$), whereas all seven tradable post-jump five-day abnormal returns sit indistinguishable from zero.

**Status:** Published 2026-12-08. Changes since are in the addenda at the end.

## Introduction

Investors trade on stories as well as cash flows, and news coverage of a firm often carries vivid emotional language. Behavioural models propose that intense fear, anger, euphoria, or surprise can push prices temporarily away from fundamental value. Those moves would leave predictable reversals once emotion cools, or brief continuation while crowds chase the story. Testing that hypothesis cleanly on live-style data requires three safeguards at once. First, the classifier and timestamps must exclude look-ahead bias. Second, the evaluation must separate stock-selection alpha from market beta and trading costs. Third, inference must adjust for multiple testing across emotions and horizons.

Earlier studies leave this practical question open on modern, free, point-in-time data. Baker and Wurgler (2006) show that market-wide investor sentiment conditions cross-sectional stock returns across firm traits, yet their composite index relies on full-sample standardization and principal components from 1962 to 2001 ([review](../../docs/literature/baker-wurgler-investor-sentiment.md)). Tetlock (2007) links newspaper pessimism to short-lived market reversals in the 1990s. His daily trading rule, however, earns gross spreads near transaction-cost break-even and shows strong reverse causality from prior returns to next-day media tone ([review](../../docs/literature/tetlock-media-sentiment.md)). Da et al. (2011, 2015) link retail search volume and household fear queries to short-term price pressure. Their attention effect concentrates in smaller stocks, and Google Trends carries publication lags and retroactive rescaling ([attention review](../../docs/literature/in-search-of-attention.md), [FEARS review](../../docs/literature/sum-of-all-fears.md)). Meanwhile, pretrained language models cannot score historical news without risking look-ahead bias from future returns, as shown by Glasserman and Lin (2024) and Gao et al. (2026).

This paper evaluates per-ticker news emotions on 132 large US equities using fixed, dated dictionaries in GDELT's Global Knowledge Graph and strictly point-in-time availability rules. Its contributions are these:

- a point-in-time measurement of seven news emotions, corporate tone, news counts, Wikipedia attention, and revealed boredom across 132 S&P 100 equities over 2023 to 2026 (3,724,138 batches and 155,520 ticker-days), showing strong industry-vocabulary effects and near-orthogonality with search attention.
- a complete family-wise test of 14 pre-registered emotion-jump strategies across seven emotions and two horizons (5 and 21 trading days), registered before any history or return was read and evaluated net of Interactive Brokers fees, range-estimated spreads, and UK tax.
- a zero-cost replay and equal-weight 1/N decomposition that separates absent pre-cost selection alpha from the 11 to 44 percentage points a year consumed by daily portfolio turnover.
- a date-portfolio event study showing reverse causality at the single-stock level, where fear and sadness news jumps follow five-day stock drops rather than predicting subsequent recoveries.

This paper answers the project's research question on market psychology and news emotions ([`docs/research-questions.md`](../../docs/research-questions.md), question 15).

## Related work

Behavioural asset-pricing studies split into stated sentiment read from text and revealed sentiment read from prices, positions, or search activity. On the market-wide side, Baker and Wurgler (2006, [review](../../docs/literature/baker-wurgler-investor-sentiment.md)) build a six-proxy sentiment index and find that high sentiment predicts lower returns on young, volatile, unprofitable, non-dividend stocks in equal-weighted portfolios. Their spreads weaken under value weighting and omit trading and short-borrow costs. Shiller (2017, [review](../../docs/literature/narrative-economics.md)) argues that contagious stories move economic decisions and calls for systematic empirical tracking of text corpora over time.

Text-based studies test whether news or message boards forecast returns. Tetlock (2007, [review](../../docs/literature/tetlock-media-sentiment.md)) extracts pessimism from *The Wall Street Journal* using rolling prior-year loadings on Harvard's General Inquirer dictionary. High pessimism predicts a one-day Dow drop followed by a reversal over days two to five, driven mostly by 1992 to 1999 rather than 1984 to 1991. His Table III also shows that prior-day Dow returns strongly predict next-day column pessimism. Antweiler and Frank (2004, [review](../../docs/literature/message-board-talk.md)) classify 1.6 million Yahoo! Finance and Raging Bull posts from the year 2000. In the August 2001 working paper read by the project's review, daily message volume strongly predicts volatility and trading volume, whereas daily post content predicts no return ($\chi^2 = 0.38$). Bollen et al. (2011, [review](../../docs/literature/twitter-mood-predicts-stock-market.md)) report that a Twitter calm dimension predicts Dow direction in 2008. Later replication work documented in the project's review shows that their result depends on a centred z-score window and short-sample selection. Mandal (2026, [review](../../docs/literature/news-sentiment-walk-forward.md)) runs a leakage-controlled walk-forward test of Valence Aware Dictionary and sEntiment Reasoner (VADER) headline sentiment on NVDA and JPM and finds no gain over price baselines (Diebold–Mariano $p = 0.61$ to $0.78$). Wang et al. (2026, [review](../../docs/literature/accounting-for-news.md)) show that the part of an 8-K event-day move explained by filing text reverses by 11% within a week and 31% within a quarter. In the largest third of firms, however, the weekly spread shrinks to 0.3 basis points.

A parallel strand tests exogenous mood shocks carrying no cash-flow news. Hirshleifer and Shumway (2003, [review](../../docs/literature/good-day-sunshine.md)) link local sunshine across 26 exchange cities to positive daily index returns in the 2001 working paper read by the project's review. That review notes that treating correlated cities as independent overstates binomial significance, whereas a single daily portfolio test avoids cross-sectional inflation. Edmans et al. (2007, [review](../../docs/literature/sports-sentiment.md)) find that national soccer losses lower local stock indices by 21.2 basis points the next trading day from 1973 to 2004. Our companion out-of-sample replication from 2005 to 2026 finds +1.7 basis points on US-listed country funds and rejects both registered strategies after costs ([soccer loss paper](../soccer-loss-effect/README.md)). Corporate news articles bundle fundamental news with emotional words, so news-emotion tests measure reactions to emotional news rather than pure mood.

Attention and trading-cost studies frame the size and turnover limits of behavioural signals. Da et al. (2011, [review](../../docs/literature/in-search-of-attention.md)) report a full-sample two-week price-pressure slope of 33.6 basis points before costs on abnormal Google search volume across Russell 3000 stocks, driven by the smaller half of firms. Their Table II finds a correlation of only 0.014 to 0.023 between log search volume and negative news sentiment. Barber et al. (2022, [review](../../docs/literature/robinhood-attention-trading.md)) likewise find that Robinhood attention herding loses 4.7% over 20 days entirely among small firms under \$1 billion in market value. Da et al. (2015, [review](../../docs/literature/sum-of-all-fears.md)) build a daily household fear index from search queries and find two-day S&P 500 reversals, though Google Trends' one-day release lag removes the first day's reversal from live execution. On trading costs, Novy-Marx and Velikov (2016, [review](../../docs/literature/trading-costs-anomalies.md)) show that effective spreads eliminate most equity anomalies whose monthly turnover exceeds 50%. On our own S&P 100 universe, the Wikipedia attention rule (`sp100-attention`) is rejected after costs. In contrast, our companion study of GDELT article counts shows that fresh overnight news cuts next-day variance quasi-likelihood (QLIKE) loss by 1.21% ($p = 1.8 \times 10^{-9}$) and volume squared error by 1.01% ([news count paper](../news-count-volatility/README.md)).

Lexicon and classifier studies explain why fine-grained emotions from financial text remain noisy. Loughran and McDonald (2011, [review](../../docs/literature/loughran-mcdonald-dictionaries.md)) prove that general psychosocial dictionaries misclassify routine business words in corporate filings. Mohammad and Turney (2013, [review](../../docs/literature/nrc-emotion-lexicon.md)) crowdsource the eight-emotion NRC lexicon and report modest inter-annotator agreement, lowest on anticipation (Fleiss $\kappa = 0.14$) and surprise ($\kappa = 0.18$) and 0.24 to 0.39 on other emotions. Demszky et al. (2020, [review](../../docs/literature/goemotions.md)) similarly find Reddit inter-rater correlations of 0.19 to 0.35 across Ekman emotions in GoEmotions. Bethmage and Zahner (2026, [review](../../docs/literature/inflation-narratives-fomc-media.md)) note, in excluding dictionary methods, that word counts are dominated by noise when tracking causal inflation stories. Language models read context better, yet Glasserman and Lin (2024, [review](../../docs/literature/gpt-sentiment-lookahead.md)) diagnose name and event contamination through headline anonymisation, and Gao et al. (2026, [review](../../docs/literature/llm-lookahead-test.md)) directly measure memorised return leakage in pre-cutoff forecasts. We therefore use fixed, dated dictionaries in GDELT and enforce formal multiple-testing controls. These include the deflated Sharpe ratio (DSR) of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). For event studies and time series, we apply date-portfolio aggregation (Kolari & Pynnönen, 2010, [review](../../docs/literature/event-study-cross-correlation.md)) and heteroskedasticity- and autocorrelation-consistent (HAC) standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)).

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. *In-sample* data are used to design or fit a rule, and *out-of-sample* data arrive outside that set. Emotion definitions were fixed on 1 December 2026 and the 14 strategies on 2 December 2026 in `docs/emotions.md` before any history or return was read, so the full 2023 to 2026 test is pre-registered. *Look-ahead bias* is the use of data not yet public when a decision is made. *Survivorship bias* occurs when delisted companies are absent from a historical sample. *Data snooping* is searching over multiple signals or horizons without adjusting significance thresholds. The *Sharpe ratio* is the annualised mean daily return over three-month US Treasury bills (`DTB3`) divided by its standard deviation ($\sqrt{252}$ scaling). *Maximum drawdown* is the largest peak-to-trough percentage drop in cumulative wealth. *Turnover* is the daily sum of absolute portfolio weight changes across all tickers. The *1/N benchmark* holds every stock in the 132-ticker universe in equal daily weights. The *deflated Sharpe ratio* (DSR) gives the probability that an observed Sharpe ratio exceeds the expected maximum under zero skill across all $N$ trials in a family (threshold 0.95). *StepM* is Romano and Wolf's (2005) step-down bootstrap test controlling family-wise error at 10% across each trial's alpha over the benchmark. The *cost model* charges Interactive Brokers US equity commissions, half of each stock's daily high-low range-estimated spread, and a 0.20% yearly borrow fee on short positions. The *UK tax regime* taxes realised gains and dividends on long-only strategies, while short strategies are scored before tax. A *paper trade* is a forward live test with no capital at risk, reserved for strategies passing every protocol check. Strategies that pass some checks wait as *candidates*, and failures are marked *rejected*.

**Data and universe.** The target universe is the 140 large US equities of `sp100-attention`: current S&P 100 members and 39 surviving former members, which creates survivorship bias. GDELT's Global Knowledge Graph publishes coded news batches every 15 minutes from 1 January 2023 through 7 December 2026. An article matches a ticker when one of its organisation strings, stripped of punctuation and legal suffixes, equals the ticker's cleaned name or aliases. Eight tickers lack 2023 to 2026 GDELT history. Alphabet's `GOOG` shares news with `GOOGL`, and seven companies (`JNJ`, `PG`, `MCD`, `LOW`, `T`, `CPB`, `MMM`) had `&`, `'s`, or digits dropped by GDELT in a way our earlier matcher missed (issue `#2007` fixed six for forward collection, while AT&T never appears as an organisation). Because those omissions reflect name formatting rather than returns, the pre-registered tests run on the remaining 132 equities. Daily split-adjusted prices and `SPY` come from Yahoo Finance, bill rates (`DTB3`) and implied volatility (`VIXCLS`) come from FRED, and daily article views come from Wikimedia (`wikipedia-pageviews`, covering all 132 equities across 154,545 matched ticker-days after the 56-day warmup and occasional missing days). GDELT returned HTTP 404 for 1,857 archived batches (1,569 in June 2025, 105 in July 2025, and 154 in March 2023), which we treat as missing observations rather than calm days.

**Daily emotion scores and jumps.** Because GDELT's Global Content Analysis Measures (GCAM) omit the NRC lexicon itself, `docs/emotions.md` mapped seven NRC emotions onto fixed WordNet Affect 1.1 (`wna`) and Linguistic Inquiry and Word Count (`liwc`) dimensions before reading any return. The map covers anger (`wna anger`, `liwc anger`), anticipation (`wna anticipation`), disgust (`wna disgust`), fear (`wna negative-fear`, `wna panic`, `liwc anxiety`), joy (`wna joy`), sadness (`wna sadness`, `liwc sadness`), and surprise (`wna surprise`). Trust has no dimension in this subset and is dropped. Loughran and McDonald's financial negative, positive, and uncertainty counts are tracked separately as corporate tone. For ticker $i$, emotion $e$, and UTC day $d$ with positive mentions ($m_{i,d} > 0$) and word count $W_{i,d} > 0$, the daily score in words per 1,000 is

$$
s_{i,e,d} = 1000 \, \frac{\sum_{b \in d} c_{i,e,b}}{\sum_{b \in d} w_{i,b}},
$$

where $c_{i,e,b}$ and $w_{i,b}$ are the emotion word count and total word count in 15-minute batch $b$. A day with no mention has no score, because silence is not calm news. Every score for UTC day $d$ becomes public at 00:00 UTC on day $d + 1$, ruling out intraday look-ahead. Let $d_1 < d_2 < \dots < d_k$ index a ticker's chronological scored days. After the first 60 scored days ($k > 60$), the trailing jump on scored day $d_k$ is

$$
z_{i,e,d_k} = \frac{s_{i,e,d_k} - \mu_{i,e,k}}{\sigma_{i,e,k}},
$$

where $\mu_{i,e,k}$ and $\sigma_{i,e,k}$ are the sample mean and standard deviation of $s_{i,e,d_{k-60}}, \dots, s_{i,e,d_{k-1}}$ across the 60 prior mention-days. Counting mention-days rather than calendar days ensures that GDELT's 404 gaps never shrink a window or trigger false jumps. A jump occurs when $z_{i,e,d_k} > 2$. Exactly 124 of the 132 equities clear 61 mention-days and can jump, and 121 have at least 200 mention-days for cross-sectional ranking. For revealed boredom, we rank stocks by the sum of their ranks in total mention-days and annualised realised volatility. For Wikipedia attention, we use Da et al.'s (2011) causal eight-week (56-day) trailing-median log ratio:

$$
a_{i,d}^{\text{wiki}} = \ln(1 + V_{i,d}) - \ln\bigl(1 + \operatorname{median}(V_{i,d-56}, \dots, V_{i,d-1})\bigr).
$$

**The 14 pre-registered strategies.** The 14 strategies (`emotion-fear-jump-5d` family, $N = 14$) test each of the seven emotions at 5- and 21-trading-day horizons against `SPY`. At each NYSE close, a strategy holds every stock with a $z_{i,e} > 2$ jump made public during the prior $h \in \{5, 21\}$ trading days, equally weighted to unit gross exposure, and holds `DTB3` bills otherwise. Fear, anger, disgust, and sadness are long-only (betting that negative overreaction reverses). Joy and anticipation are short-only via `side: sign` (betting that euphoria and priced-in expectation fade). Surprise has no pre-registered sign, so it is coded long and read two-sided. Every strategy runs through `open_familyoffice/harness.py` (`PROTOCOL_VERSION = 6`), which trims warmup bars until at least one ticker can evaluate. This gives 940 daily periods from 10 March 2023 for 5-day rules and 924 periods from 3 April 2023 for 21-day rules. The harness also runs a planted look-ahead oracle and fits Fama–French five-factor plus momentum (FF5 + Mom) regressions.

**Pre-cost replay and event study.** To separate absent signal from trading costs and mega-cap concentration in `SPY`, we replay all 14 rules at zero cost on the exact same dates. We score each daily return against `SPY` and the 132-stock 1/N benchmark ($r^{\text{EW}}_t$ for longs, and $-r^{\text{EW}}_t + r^{\text{bill}}_t$ for shorts) using Newey–West HAC standard errors at plug-in lag $\lfloor 4 (T/100)^{2/9} \rfloor = 6$. To test reverse causality alongside forward predictability without treating correlated firms as independent (Kolari & Pynnönen, 2010), we build one equal-weight date portfolio per publication date $t$ across all jumping stocks. We then measure abnormal returns over 1/N on pre-jump windows $[t-1, t]$ and $[t-5, t]$ and tradable post-jump windows $[t, t+1]$, $[t, t+5]$, and $[t, t+21]$, using HAC lags of 6, 5, and 21.

**Figures and authorship.** Figure 3 moves via `scripts/figure_motion.py`. It reveals one calendar quarter at a time from 2023-Q2 to 2026-Q4 because its argument shows how gross emotion selection tracks 1/N while daily turnover drag compounds over time. No model is listed as an author. An Antigravity agent (Gemini) ran the 14 family backtests, wrote the study script and manuscript, and assigned a fresh research subagent to audit every citation and numerical claim.

## Which emotions does each stock bring out in the news?

GDELT coverage across the 132 equities is steeply skewed, and cross-ticker emotion averages mirror each company's industry vocabulary as much as investor mood (Table 1 and Figure 1). Across all 155,520 ticker-days from 3,724,138 fifteen-minute batches, coverage spans over three orders of magnitude. Meta Platforms appears in 136,035 batches on nearly every calendar day, whereas BNY Mellon appears in a single batch (`mention_days = 1`), and eight tickers never reach 61 mention-days. Over all 155,520 ticker-days, sadness is the largest category (mean 6.81 words per 1,000), followed by anger (3.46) and fear (2.30). Positive or acute categories are far sparser: anticipation (0.75), joy (0.49), surprise (0.22), and disgust (0.17).

**Table 1.** Daily news emotion scores (words per 1,000) across 155,520 ticker-days (132 equities, 2023 to 2026). Cross-ticker standard deviations and top/bottom rankings use the 121 equities with at least 200 mention-days.

| Emotion | Pooled mean | Pooled SD | Cross-ticker SD | Total $+2\sigma$ jumps | Highest three tickers (words/1,000) | Lowest three tickers (words/1,000) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Fear | 2.30 | 2.13 | 0.74 | 7,651 | NFLX (4.49), PFE (4.22), AIG (3.59) | ISRG (0.96), KMI (0.96), APA (0.54) |
| Anger | 3.46 | 2.79 | 1.36 | 7,525 | LMT (9.42), NFLX (7.41), META (6.80) | AMT (1.55), ABBV (1.47), ISRG (1.37) |
| Disgust | 0.17 | 0.35 | 0.09 | 7,896 | NFLX (0.58), AIG (0.46), DIS (0.45) | TMO (0.04), APA (0.04), ISRG (0.02) |
| Sadness | 6.81 | 2.82 | 1.04 | 6,494 | META (9.69), GOOGL (9.51), LLY (9.40) | RTX (4.70), APA (4.42), GD (4.05) |
| Joy | 0.49 | 0.78 | 0.30 | 7,542 | NFLX (1.36), SBUX (1.24), ADBE (1.21) | ISRG (0.10), APA (0.09), KMI (0.09) |
| Anticipation | 0.75 | 0.73 | 0.15 | 7,671 | NVDA (1.14), NFLX (1.13), GS (1.13) | ABBV (0.47), DHR (0.43), TMO (0.35) |
| Surprise | 0.22 | 0.38 | 0.12 | 7,693 | NFLX (0.67), KO (0.52), SBUX (0.51) | DHR (0.04), ABBV (0.04), TMO (0.02) |

![Figure 1](media/profiles.svg)

**Figure 1.** Cross-ticker emotion ranges across 121 well-covered S&P 100 equities (2023 to 2026), scaled as a multiple of each emotion's universe mean (1.0x). Open circles mark the lowest-scoring ticker and filled dots mark the highest-scoring ticker, with raw mean words per 1,000 in parentheses.

The highest-scoring firms highlight a domain-lexicon confound that extends Loughran and McDonald's (2011) critique from 10-K filings to general news. Netflix (`NFLX`) tops four of the seven emotions—fear (4.49, 2.0 times the mean), disgust (0.58, 3.4 times), joy (1.36, 2.8 times), and surprise (0.67, 3.0 times)—and places second on anger and anticipation. Entertainment reviews routinely use affective words (*thriller*, *horror*, *delight*, *shock*) to describe shows rather than investor sentiment toward Netflix shares. Lockheed Martin (`LMT`) leads anger at 9.42 words per 1,000 (2.7 times the mean) through military conflict reporting. Pfizer (`PFE`, 4.22) and AIG (`AIG`, 3.59) sit near the top of fear through disease and insurance-risk coverage, while Nvidia (`NVDA`, 1.14) and Goldman Sachs (`GS`, 1.13) lead anticipation through product starts and market forecasts. At the quiet end, our revealed boredom ranking (lowest mention-days combined with lowest realised volatility) picks out steady retail, insurance, defence, and utility firms. The top five are TJX Companies (179 mention-days, 19.2% volatility), The Hartford (32 days, 20.8%), BNY Mellon (1 day, 22.2%), General Dynamics (241 days, 20.3%), and Exelon (926 days, 19.7%). Trailing 60-day standardization removes fixed industry baselines before testing jumps, though shifts in topic mix still add noise.

Daily correlations show that news emotions co-move strongly with financial negativity but remain nearly orthogonal to retail attention (Table 2). Across 154,545 matched ticker-days, abnormal Wikipedia attention correlates with the seven emotions at only $r = +0.015$ (anticipation) to $+0.053$ (anger), echoing Da et al.'s (2011) near-zero correlation between search volume and news negativity. Raw log mention counts correlate only modestly with emotion scores ($r = +0.084$ to $+0.246$). In contrast, Loughran and McDonald's financial negative tone correlates strongly with anger ($r = +0.494$), fear ($r = +0.445$), and sadness ($r = +0.394$), while financial uncertainty correlates strongly with fear ($r = +0.505$). Negative GDELT emotions therefore track negative and uncertain corporate news rather than content-free investor mood.

**Table 2.** Pooled daily Pearson correlations between the seven news emotions and attention or financial-tone measures across 155,520 ticker-days (154,545 ticker-days for Wikipedia views).

| Emotion | $\ln(1 + \text{mentions})$ | $\ln(1 + \text{Wiki views})$ | Abnormal Wiki attention | LM negative tone | LM positive tone | LM uncertainty |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fear | +0.176 | +0.103 | +0.047 | +0.445 | +0.194 | +0.505 |
| Anger | +0.246 | +0.148 | +0.053 | +0.494 | +0.101 | +0.178 |
| Disgust | +0.131 | +0.088 | +0.020 | +0.178 | +0.076 | +0.136 |
| Sadness | +0.210 | +0.116 | +0.027 | +0.394 | +0.053 | +0.222 |
| Joy | +0.134 | +0.120 | +0.016 | +0.073 | +0.252 | +0.045 |
| Anticipation | +0.084 | +0.052 | +0.015 | +0.061 | +0.133 | +0.175 |
| Surprise | +0.145 | +0.111 | +0.031 | +0.161 | +0.116 | +0.169 |

## Do the 14 pre-registered emotion-jump strategies beat SPY after costs?

All 14 pre-registered strategies fail the evaluation protocol net of costs, leaving zero candidates and zero paper trades (Table 3). Every strategy passes the planted look-ahead check, showing point-in-time execution. Across the 14-trial family, however, every trial records a DSR of 0.000 against the 0.95 bar and fails StepM on alpha over `SPY` at 10% family-wise error. Mean daily excess returns against `SPY` are negative for every strategy (−4.34 to −34.07 basis points a day), and annualised FF5 + Mom alphas run from −9.2% to −57.6% a year.

**Table 3.** Net-of-cost results for all 14 pre-registered strategies on 132 S&P 100 equities against `SPY`. Five-day rules cover 940 periods from 10 March 2023 to 7 December 2026 (`SPY` +18.8% a year, Sharpe +0.93). Twenty-one-day rules cover 924 periods from 3 April 2023 to 7 December 2026 (`SPY` +17.7% a year, Sharpe +0.86). Every trial has DSR = 0.000, StepM = fail, and verdict = rejected.

| Strategy | Side | Return a year | Volatility | Sharpe | Max DD | Costs (% cap) | Daily turn | SPY beta | Excess vs SPY (bp/d) | FF5+Mom alpha (%/yr) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `emotion-fear-jump-5d` | Long | −24.7% | 15.2% | −2.09 | −66.8% | 108.3% | 34.9% | +0.89 | −18.16 | −43.8% $\pm$ 3.4% |
| `emotion-fear-jump-21d` | Long | +3.6% | 14.4% | +0.00 | −21.2% | 56.5% | 7.5% | +0.88 | −5.36 | −12.0% $\pm$ 2.0% |
| `emotion-anger-jump-5d` | Long | −20.6% | 15.2% | −1.74 | −59.7% | 115.8% | 34.8% | +0.88 | −16.08 | −38.2% $\pm$ 3.5% |
| `emotion-anger-jump-21d` | Long | +1.6% | 14.3% | −0.13 | −20.9% | 58.4% | 8.0% | +0.87 | −6.04 | −13.8% $\pm$ 2.2% |
| `emotion-disgust-jump-5d` | Long | −22.4% | 14.4% | −2.00 | −64.2% | 112.9% | 34.3% | +0.85 | −17.03 | −40.9% $\pm$ 2.9% |
| `emotion-disgust-jump-21d` | Long | +6.9% | 13.9% | +0.23 | −18.5% | 58.5% | 7.3% | +0.85 | −4.34 | −9.2% $\pm$ 1.8% |
| `emotion-sadness-jump-5d` | Long | −21.9% | 15.7% | −1.79 | −62.8% | 116.0% | 36.4% | +0.92 | −16.72 | −40.2% $\pm$ 3.7% |
| `emotion-sadness-jump-21d` | Long | +4.6% | 14.7% | +0.07 | −21.9% | 62.3% | 8.3% | +0.91 | −4.96 | −11.2% $\pm$ 2.3% |
| `emotion-joy-jump-5d` | Short | −48.0% | 14.8% | −4.64 | −91.6% | 71.4% | 33.7% | −0.86 | −32.87 | −54.5% $\pm$ 3.4% |
| `emotion-joy-jump-21d` | Short | −24.1% | 14.0% | −2.22 | −64.9% | 35.4% | 7.5% | −0.85 | −17.51 | −19.1% $\pm$ 2.0% |
| `emotion-anticipation-jump-5d` | Short | −49.5% | 15.3% | −4.70 | −92.6% | 68.9% | 35.2% | −0.87 | −34.07 | −57.6% $\pm$ 3.8% |
| `emotion-anticipation-jump-21d` | Short | −24.3% | 14.0% | −2.24 | −65.2% | 38.7% | 8.4% | −0.85 | −17.62 | −19.4% $\pm$ 2.0% |
| `emotion-surprise-jump-5d` | Long | −24.5% | 14.9% | −2.12 | −67.7% | 110.3% | 34.8% | +0.87 | −18.09 | −44.8% $\pm$ 3.3% |
| `emotion-surprise-jump-21d` | Long | +4.8% | 14.0% | +0.08 | −21.3% | 57.2% | 7.4% | +0.86 | −4.85 | −11.3% $\pm$ 1.9% |

Three patterns govern Table 3. First, pooling 132 stocks with a $2\sigma$ trigger keeps each book invested on 99.4% to 100.0% of sessions, creating near-unit equity beta (+0.85 to +0.92 long, −0.85 to −0.87 short). Second, the five-day horizon forces 33.7% to 36.4% daily turnover, so commissions and range spreads consume 108.3% to 116.0% of initial capital on the long strategies (211% to 265% of gross Sharpe). Extending the hold to 21 days cuts turnover roughly fourfold to 7.3%–8.4%, yet costs still consume 56.5% to 62.3% of starting capital (64% to 85% of gross Sharpe). Even the best trial, `emotion-disgust-jump-21d` (+6.9% a year, Sharpe +0.23, maximum drawdown −18.5%), trails `SPY` by 10.8 percentage points a year and carries an FF5 + Mom alpha of −9.2% $\pm$ 1.8% a year. Third, shorting equities after joy or anticipation jumps during a strong equity rally loses −24.1% to −49.5% a year, with drawdowns reaching −92.6%. On surprise (read two-sided on daily return differences against `SPY`), net excess is −18.07 basis points a day (HAC $t = -11.54$, $p < 10^{-4}$) at 5 days and −4.67 basis points (HAC $t = -3.85$, $p = 0.0001$) at 21 days.

## Do trading costs hide a pre-cost signal, or is the signal absent?

Range-estimated spreads can overstate execution costs for liquid S&P 100 stocks, and mega-cap dominance in `SPY` can penalise equal-weighted portfolios. Replaying all 14 rules at zero trading cost against the 132-stock 1/N benchmark tests whether costs or benchmark weighting hide an underlying edge. They do not: the pre-cost selection signal is absent (Table 4 and Figure 2).

**Table 4.** Zero-cost (gross) replay of all 14 strategies against equal-weight 1/N of the 132 equities (2023 to 2026). Cost drag is gross minus net annual return. Excess over 1/N is in basis points per day with Newey–West HAC $t$-statistics and pre-registered one-sided $p$-values (two-sided for surprise).

| Strategy | Mean held tickers | Gross a year | Gross Sharpe | Cost drag (pp/yr) | Gross vs 1/N (bp/d) | $t$ (HAC) | $p$ | Net vs 1/N (bp/d) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `emotion-fear-jump-5d` | 31.4 | +13.4% | +0.60 | 38.1 | −1.76 | −1.39 | 0.917 | −18.07 |
| `emotion-fear-jump-21d` | 82.5 | +16.4% | +0.81 | 12.9 | −0.59 | −1.33 | 0.908 | −5.26 |
| `emotion-anger-jump-5d` | 30.4 | +17.6% | +0.84 | 38.2 | −0.31 | −0.26 | 0.603 | −15.99 |
| `emotion-anger-jump-21d` | 80.6 | +15.3% | +0.75 | 13.7 | −0.98 | −1.86 | 0.968 | −6.02 |
| `emotion-disgust-jump-5d` | 32.4 | +19.5% | +0.98 | 41.9 | +0.26 | +0.26 | 0.398 | −16.94 |
| `emotion-disgust-jump-21d` | 83.7 | +20.9% | +1.10 | 13.9 | +0.87 | +2.08 | 0.019 | −4.01 |
| `emotion-sadness-jump-5d` | 27.5 | +21.8% | +1.02 | 43.7 | +1.11 | +0.75 | 0.225 | −16.62 |
| `emotion-sadness-jump-21d` | 76.6 | +19.5% | +0.97 | 14.8 | +0.46 | +0.85 | 0.198 | −4.83 |
| `emotion-joy-jump-5d` | 31.9 | −15.2% | −1.32 | 32.8 | −0.65 | −0.58 | 0.718 | −20.10 |
| `emotion-joy-jump-21d` | 83.4 | −13.3% | −1.26 | 10.8 | −0.02 | −0.04 | 0.516 | −5.32 |
| `emotion-anticipation-jump-5d` | 31.7 | −15.5% | −1.28 | 34.0 | −0.77 | −0.60 | 0.727 | −21.30 |
| `emotion-anticipation-jump-21d` | 82.4 | −11.5% | −1.12 | 12.8 | +0.78 | +1.65 | 0.050 | −5.43 |
| `emotion-surprise-jump-5d` | 31.9 | +12.4% | +0.55 | 36.9 | −2.15 | −1.80 | 0.072 | −18.01 |
| `emotion-surprise-jump-21d` | 83.7 | +18.9% | +0.98 | 14.1 | +0.24 | +0.56 | 0.576 | −4.81 |

![Figure 2](media/trials.svg)

**Figure 2.** Mean daily excess return over equal-weight 1/N of the 132 equities (basis points per day) for all 14 pre-registered strategies. Open circles show zero-cost gross returns, and filled dots show net returns after Interactive Brokers fees and range spreads, with 95% Newey–West intervals.

Table 4 isolates both sources of failure. Because 6,494 to 7,896 jumps occur per emotion across 124 active tickers, a five-day hold averages 27.5 to 32.4 positions each day, and a 21-day hold averages 76.6 to 83.7 positions (over 60% of the universe). Even at zero cost against equal-weight 1/N, seven of 14 gross excess returns carry the opposite sign of the hypothesis, and zero of 14 pass Bonferroni or Holm correction across 14 trials. The largest unadjusted positive point estimate (`emotion-disgust-jump-21d`, +0.87 basis points a day, $t = +2.08$, one-sided $p = 0.019$) gives a Bonferroni-adjusted $p$-value of 0.266 and is more than offset by its 13.9 percentage-point annual cost drag.

![Figure 3](media/buildup.svg)

**Figure 3.** Animated cumulative return from April 2023 to December 2026 across 15 quarters for the equal-weight average of the five long emotion rules (21-day gross, 21-day net, and 5-day net) beside the 132-stock 1/N benchmark. The animation reveals one calendar quarter at a time.

Figure 3 traces this divergence over time. Across all 15 quarters from 2023-Q2 to 2026-Q4, the five-emotion 21-day gross basket tracks the 132-stock 1/N benchmark almost line-for-line, ending at +85.1% against 1/N's +85.4% (a gap of −0.3 percentage points over 3.7 years). The five-day gross basket finishes slightly lower at +73.5%. Meanwhile, daily turnover pulls the net curves steadily downward every quarter, leaving the 21-day net average at +16.8% (a 68.3 percentage-point wedge) and the 5-day net average at −62.5% (a 135.9 percentage-point wedge).

## Do emotion jumps predict returns or follow them?

To test timing directly without portfolio turnover distortions, we run a date-portfolio event study around every $+2\sigma$ jump (Table 5 and Figure 4). On each publication date $t$, we average abnormal returns over 1/N across all stocks whose jump became public before close $t$. We measure both pre-publication abnormal returns preceding the news (`pre_1d` and `pre_5d`) and tradable returns after publication (`post_1d`, `post_5d`, and `post_21d`).

**Table 5.** Date-portfolio event study of abnormal returns over 1/N (basis points, with Newey–West HAC $t$-statistics in parentheses) before and after $+2\sigma$ GDELT emotion jumps, 2023 to 2026.

| Emotion | Total jumps | Pre-jump 1d | Pre-jump 5d | Post-jump 1d | Post-jump 5d | Post-jump 21d |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fear | 7,625 | −7.7 (−2.16) | −31.9 (−3.82) | +0.5 (+0.18) | −1.9 (−0.19) | +5.3 (+0.32) |
| Sadness | 6,456 | −8.2 (−2.15) | −27.3 (−3.08) | −1.8 (−0.51) | +14.8 (+1.42) | +25.6 (+1.50) |
| Anger | 7,490 | +3.9 (+1.31) | +12.9 (+1.53) | −3.8 (−1.15) | −1.5 (−0.17) | −10.5 (−0.68) |
| Disgust | 7,860 | +2.7 (+0.82) | −4.2 (−0.57) | −0.5 (−0.19) | +8.2 (+1.16) | +25.5 (+1.63) |
| Joy | 7,511 | −0.5 (−0.21) | −2.1 (−0.34) | +0.3 (+0.11) | +8.2 (+1.12) | +17.0 (+0.98) |
| Anticipation | 7,639 | +1.9 (+0.59) | +9.4 (+1.25) | +1.7 (+0.59) | +14.7 (+1.64) | −12.7 (−0.73) |
| Surprise | 7,658 | −2.0 (−0.63) | +7.6 (+1.02) | +2.6 (+0.72) | −2.3 (−0.24) | +26.0 (+1.05) |

![Figure 4](media/mechanisms.svg)

**Figure 4.** Date-portfolio mean five-day abnormal return over 1/N (basis points) before each emotion jump becomes public (filled dots) compared against the tradable five-day window after publication (open circles), with 95% Newey–West intervals.

The event study matches Tetlock's (2007) reverse-causality finding at the single-stock level. Fear jumps follow statistically significant stock drops of −7.7 basis points on the news day ($t = -2.16$) and −31.9 basis points over the preceding five trading days ($t = -3.82$, two-sided $p = 0.00013$). Sadness jumps follow a similar drop of −8.2 basis points on the news day ($t = -2.15$) and −27.3 basis points over the prior week ($t = -3.08$, two-sided $p = 0.0021$). Once scores become public at 00:00 UTC and an investor can trade at the next close, forward predictability vanishes. Every one of the 21 tradable post-jump cells (`post_1d`, `post_5d`, and `post_21d` across all seven emotions) stays within $|t| \le 1.64$, and every 95% interval crosses zero. Newsrooms write fearful and sad stories after stocks fall, and large-cap prices adjust before daily scores are tradable.

Exploratory subgroup tests match this null while highlighting one cross-sectional pattern for future study (Table 6). Splitting the 124 active stocks into coverage terciles shows negative 21-day post-jump abnormal returns after negative emotions in the middle (−15.0 basis points) and top (−23.0 basis points) terciles. In the lowest coverage tercile (68 to 1,316 mention-days, 41 stocks), 21-day post-jump abnormal returns reach +51.9 basis points ($t = +2.49$, unadjusted exploratory split). Conditioning on market volatility (`VIXCLS` above versus below its 16.5 median, motivated by Baker & Wurgler, 2006, and Da et al., 2015) shows no material gap in gross excess over 1/N. The 21-day long basket averages −0.31 basis points a day in low-VIX sessions against +0.32 in high-VIX sessions. Calendar-year gross excess likewise hovers near zero in every year from 2023 to 2026 (−0.67 to +0.65 basis points a day), while net excess remains deeply negative every year ($t = -5.78$ to $-11.51$).

**Table 6.** Exploratory subgroup diagnostics (not pre-registered). Top panel: date-portfolio post-jump abnormal returns over 1/N (basis points) by coverage tercile. Bottom panel: mean daily gross and net excess over 1/N (basis points per day) for the five-emotion 21-day long basket by prior-day `VIXCLS` regime (median 16.5) and calendar year.

| Subgroup | Bucket | Sample | Metric 1 (bp) | $t_1$ | Metric 2 (bp) | $t_2$ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Negative 4 emotions (tercile) | Low coverage (68–1,316d) | 41 tickers | +0.9 (5d) | +0.10 | +51.9 (21d) | +2.49 |
| Negative 4 emotions (tercile) | Mid coverage (1,318–1,417d) | 41 tickers | +4.2 (5d) | +0.56 | −15.0 (21d) | −0.86 |
| Negative 4 emotions (tercile) | High coverage (1,417–1,420d) | 42 tickers | −2.5 (5d) | −0.37 | −23.0 (21d) | −1.23 |
| Positive 2 emotions (tercile) | Low coverage (68–1,316d) | 41 tickers | +12.0 (5d) | +0.98 | +29.1 (21d) | +0.93 |
| Positive 2 emotions (tercile) | Mid coverage (1,318–1,417d) | 41 tickers | +10.1 (5d) | +1.02 | −18.5 (21d) | −0.93 |
| Positive 2 emotions (tercile) | High coverage (1,417–1,420d) | 42 tickers | +6.5 (5d) | +0.82 | −19.8 (21d) | −0.92 |
| 21d long basket (VIX regime) | Low VIX ($\le 16.5$) | 470 days | −0.31 (gross/d) | −0.79 | −4.67 (net/d) | −12.32 |
| 21d long basket (VIX regime) | High VIX ($> 16.5$) | 454 days | +0.32 (gross/d) | +0.68 | −5.32 (net/d) | −10.56 |
| 21d long basket (year) | 2023 | 188 days | +0.65 (gross/d) | +0.91 | −4.18 (net/d) | −5.78 |
| 21d long basket (year) | 2024 | 252 days | −0.29 (gross/d) | −0.64 | −4.58 (net/d) | −9.72 |
| 21d long basket (year) | 2025 | 250 days | −0.67 (gross/d) | −1.31 | −6.12 (net/d) | −11.51 |
| 21d long basket (year) | 2026 | 234 days | +0.50 (gross/d) | +0.63 | −4.86 (net/d) | −5.86 |

## Discussion

Combined with our companion studies, these results establish a sharp empirical boundary for free news and attention data on large US equities. Directional return prediction fails across three separate tests on this universe. Wikipedia attention (`sp100-attention`) is rejected with a net Sharpe ratio of +0.03 against 1/N's +0.83. All 14 pre-registered GDELT news-emotion strategies are rejected with DSR = 0.000 and near-zero pre-cost selection alpha. Our out-of-sample test of Edmans et al.'s (2007) soccer mood effect finds +1.7 basis points and rejects both strategies ([soccer loss paper](../soccer-loss-effect/README.md)). Yet on the exact same GDELT feed, fresh overnight article counts significantly improve next-day volatility and volume forecasts, cutting variance QLIKE loss by 1.21% ($p = 1.8 \times 10^{-9}$) and volume squared error by 1.01% ([news count paper](../news-count-volatility/README.md)). Public news arrival forecasts the *scale* of next-session trading activity, whereas lexical emotion scores do not forecast the *direction* of future returns.

Four mechanisms explain this return null and tie our results to the reviewed literature. First, **measurement noise in emotion lexicons** is high. Mohammad and Turney (2013) report Fleiss $\kappa$ of just 0.14 on anticipation and 0.18 on surprise, Demszky et al. (2020) report inter-rater correlations of 0.19 to 0.35 in GoEmotions, and our cross-ticker profiles show general dictionaries conflating industry topics with investor mood, echoing Loughran and McDonald (2011) and Bethmage and Zahner (2026). A null on noisy lexicon counts—especially anticipation and surprise—is therefore weaker evidence against a psychological effect than a null on a clean causal narrative measure. Second, **reverse causality** dominates at daily resolution. Matching Tetlock (2007), fear and sadness spikes follow five-day price declines of 27 to 32 basis points rather than forecasting rebounds, and matching Mandal (2026), daily lexicon polarity adds no forward return signal under strict session alignment. Third, **large-cap market efficiency** limits slow public-news mispricing. Baker and Wurgler (2006), Da et al. (2011), Barber et al. (2022), and Wang et al. (2026) all locate behavioural price pressure in smaller, harder-to-arbitrage firms rather than S&P 100 stocks. Our exploratory low-coverage tercile (+51.9 basis points at 21 days, $t = +2.49$) points in the same direction, though it requires a separate pre-registered test on smaller firms. Fourth, **turnover cost** overwhelms high-frequency event rules: consistent with Novy-Marx and Velikov (2016), daily rebalancing across 30 to 80 names consumes 11 to 44 percentage points a year. Because no emotion series holds up out of sample, we add no emotion return edge to the repository's dependency graph.

## Limitations

- **Short bull-market sample:** GDELT's local back-fill starts on 1 January 2023, giving 924 to 940 trading days (3.7 years) during a strong equity rally (`SPY` +17.7% to +18.8% a year) with no major historical crisis window. Short strategies face an unusually severe headwind in this period.
- **Large-cap and survivor-biased universe:** The 132 equities are current and surviving former S&P 100 members. Delisted firms are missing, and smaller equities—where behavioural effects typically concentrate—are outside the sample.
- **Missing tickers and GDELT gaps:** Eight of the 140 `sp100-attention` tickers (`GOOG`, `JNJ`, `PG`, `MCD`, `LOW`, `T`, `CPB`, `MMM`) lack 2023 to 2026 GDELT history (six are being back-filled in `#2007`), and GDELT returned 404 for 1,857 archived batches. Missing batches are skipped cleanly by the 60-mention-day window, and any rerun after `#2007` would be a new trial.
- **Noisy general lexicons and missing trust:** GCAM's WordNet Affect and LIWC dimensions omit trust, carry low human agreement on anticipation and surprise, and mix industry vocabulary with investor sentiment. Pretrained language models remain untested on 2023 to 2026 news because historical scoring requires post-release text to prevent look-ahead leakage, as argued by Glasserman and Lin (2024) and Gao et al. (2026).
- **Spread approximation and short tax:** Range-estimated spreads can overstate execution costs for mega-cap equities, and UK tax rules here do not cover short positions. Our zero-cost replay shows that the null selection signal does not depend on the spread model.
- **News bundled with mood:** Unlike weather or soccer matches, corporate news carries fundamental information alongside emotional words, so our tests evaluate emotional news rather than pure exogenous mood.

## Conclusion

Per-ticker news emotions from GDELT's Global Knowledge Graph reflect persistent industry-vocabulary differences across companies, co-move with financial negativity, and stay nearly orthogonal to Wikipedia search attention. They also spike *after* five-day stock declines on fear (−31.9 basis points, $t = -3.82$) and sadness (−27.3 basis points, $t = -3.08$). Across all 14 pre-registered daily strategies on 132 S&P 100 equities from 2023 to 2026, news-emotion jumps fail to predict forward returns. Zero of 14 trials survive multiple-testing deflation or StepM after costs, zero clear multiple-testing correction even at zero cost against equal-weight 1/N, and daily turnover erodes returns by 11 to 44 percentage points a year. On large US equities, public news counts predict overnight volatility and volume, whereas dictionary-based news emotions provide no tradable return edge.

## References

- Antweiler, W., & Frank, M. Z. (2004). *Is all that talk just noise? The information content of internet stock message boards*. Journal of Finance, 59(3), 1259–1294. [doi.org/10.1111/j.1540-6261.2004.00662.x](https://doi.org/10.1111/j.1540-6261.2004.00662.x).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baker, M., & Wurgler, J. (2006). *Investor sentiment and the cross-section of stock returns*. Journal of Finance, 61(4), 1645–1680. [doi.org/10.1111/j.1540-6261.2006.00885.x](https://doi.org/10.1111/j.1540-6261.2006.00885.x).
- Barber, B. M., Huang, X., Odean, T., & Schwarz, C. (2022). *Attention-induced trading and returns: Evidence from Robinhood users*. Journal of Finance, 77(6), 3141–3190. [doi.org/10.1111/jofi.13183](https://doi.org/10.1111/jofi.13183).
- Bethmage, E., & Zahner, J. (2026). *Tracing the spread of inflation narratives: The transmission of FOMC communication to household expectations via the media*. Hannover Economic Papers, dp-753. [econpapers.repec.org/RePEc:han:dpaper:dp-753](https://econpapers.repec.org/RePEc:han:dpaper:dp-753).
- Bollen, J., Mao, H., & Zeng, X.-J. (2011). *Twitter mood predicts the stock market*. Journal of Computational Science, 2(1), 1–8. [doi.org/10.1016/j.jocs.2010.12.007](https://doi.org/10.1016/j.jocs.2010.12.007).
- Da, Z., Engelberg, J., & Gao, P. (2011). *In search of attention*. Journal of Finance, 66(5), 1461–1499. [doi.org/10.1111/j.1540-6261.2011.01679.x](https://doi.org/10.1111/j.1540-6261.2011.01679.x).
- Da, Z., Engelberg, J., & Gao, P. (2015). *The sum of all FEARS: Investor sentiment and asset prices*. Review of Financial Studies, 28(1), 1–32. [doi.org/10.1093/rfs/hhu072](https://doi.org/10.1093/rfs/hhu072).
- Demszky, D., Movshovitz-Attias, D., Ko, J., Cowen, A., Nemade, G., & Ravi, S. (2020). *GoEmotions: A dataset of fine-grained emotions*. Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics, 4040–4054. [doi.org/10.18653/v1/2020.acl-main.372](https://doi.org/10.18653/v1/2020.acl-main.372).
- Edmans, A., García, D., & Norli, Ø. (2007). *Sports sentiment and stock returns*. Journal of Finance, 62(4), 1967–1998. [doi.org/10.1111/j.1540-6261.2007.01262.x](https://doi.org/10.1111/j.1540-6261.2007.01262.x).
- Gao, Z., Jiang, W., & Yan, Y. (2026). *Detecting lookahead bias in LLM forecasts*. arXiv preprint. [arXiv:2512.23847](https://arxiv.org/abs/2512.23847).
- Glasserman, P., & Lin, C. (2024). *Assessing look-ahead bias in stock return predictions generated by GPT sentiment analysis*. Journal of Financial Data Science, 6(1), 25–42. [doi.org/10.3905/jfds.2023.1.143](https://doi.org/10.3905/jfds.2023.1.143).
- Hirshleifer, D., & Shumway, T. (2003). *Good day sunshine: Stock returns and the weather*. Journal of Finance, 58(3), 1009–1032. [doi.org/10.1111/1540-6261.00556](https://doi.org/10.1111/1540-6261.00556).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- Loughran, T., & McDonald, B. (2011). *When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks*. Journal of Finance, 66(1), 35–65. [doi.org/10.1111/j.1540-6261.2010.01625.x](https://doi.org/10.1111/j.1540-6261.2010.01625.x).
- Mandal, S. (2026). *Does news sentiment add to return forecasts? A leakage-controlled walk-forward evaluation with market-aligned labels*. arXiv preprint. [arXiv:2611.40394](https://arxiv.org/abs/2611.40394).
- Mohammad, S. M., & Turney, P. D. (2013). *Crowdsourcing a word–emotion association lexicon*. Computational Intelligence, 29(3), 436–465. [arXiv:1308.6297](https://arxiv.org/abs/1308.6297).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Novy-Marx, R., & Velikov, M. (2016). *A taxonomy of anomalies and their trading costs*. Review of Financial Studies, 29(1), 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Shiller, R. J. (2017). *Narrative economics*. American Economic Review, 107(4), 967–1004. [nber.org/papers/w23075](https://www.nber.org/papers/w23075).
- Tetlock, P. C. (2007). *Giving content to investor sentiment: The role of media in the stock market*. Journal of Finance, 62(3), 1139–1168. [doi.org/10.1111/j.1540-6261.2007.01232.x](https://doi.org/10.1111/j.1540-6261.2007.01232.x).
- Wang, Z., Rachev, S. T., & Fabozzi, F. J. (2026). *Accounting for news*. arXiv preprint. [arXiv:2611.36771](https://arxiv.org/abs/2611.36771).

## Appendices

### Reproduce

Every strategy backtest is recorded in `backtests/emotion-*.json` with StepM seed `0`. The study results and figures reproduce from the shared local store (`~/.cache/open-familyoffice/backtests/shared`) as follows:

```bash
uv run python scripts/backtest.py emotion-fear-jump-5d --family
uv run python scripts/market_psychology_study.py
uv run python scripts/paper_figures.py
uv run --with playwright==1.65.2 python scripts/social_images.py
```

Data licences are open and public. GDELT Global Knowledge Graph allows unrestricted research and commercial use with attribution (`registry/datasets/gdelt.yaml`). Wikimedia pageviews are public domain / CC0 (`registry/datasets/wikipedia-pageviews.yaml`). Yahoo Finance daily prices are free unofficial public data (`registry/datasets/yahoo-finance.yaml`). FRED `DTB3` and `VIXCLS` are public federal statistical series (`registry/datasets/fred.yaml`).

### Revealed boredom ranking

Among the 132 equities, five stocks sit lowest on the combined rank of GDELT mention-days and annualised realised volatility (2023 to 2026). They are TJX Companies (179 mention-days, 19.2% volatility), The Hartford (32 days, 20.8%), BNY Mellon (1 day, 22.2%), General Dynamics (241 days, 20.3%), and Exelon (926 days, 19.7%).

## Addenda

### 2026-12-23

**A rerun with page titles counted for six brands keeps each verdict (#3811).** The news feed of this paper counts an article for a stock when the article's organisations name the company. GDELT rarely names six brands as organisations: Amazon, Apple, Tesla, Uber, Nike and Cisco. Since #3447, an article also counts for them when its page title has the brand. In a hand-labelled sample, 92% to 100% of these matches were about the company ([analysis](../../docs/analyses/gdelt-title-match.md)). Issue #3811 read GDELT's archive again from January 2023, so the six series now have one definition over the whole test. Amazon has 411,784 mentions before 22 December 2026, against 2,389 before the change. Apple has 500,960, against 66,488.

We reran the 14 strategies on the new series, from 2023 to 22 December 2026. The project's records before this rerun, of 16 December 2026, already paid quoted spreads and not the range-estimated spreads of Table 3. So Table A1 compares the new records with those records, on the days that both share. The new news changes the return of a strategy by −1.0 to +2.0 percentage points a year. All 14 strategies are still rejected. The largest deflated Sharpe ratio is 0.004, over the family's 15 trials, and none passes StepM. So the main conclusion of this paper stands. The profiles, the replay at zero cost and the event study above were not run again, and they describe the first series.

**Table A1.** The 14 strategies after the rerun of 23 December 2026, net of costs. The first two columns are the return a year on the shared days, with the earlier and the new news series. The other columns are over the whole new test: 951 days for the five-day rules and 935 for the 21-day rules. `SPY` earned +19.2% and +18.0% a year over the two spans, with Sharpe ratios of +0.98 and +0.91.

| Strategy | Shared days, earlier news | Shared days, new news | Return a year | Sharpe | Max DD | DSR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `emotion-fear-jump-5d` | +4.2% | +6.2% | +8.2% | +0.31 | −16.9% | 0.000 |
| `emotion-fear-jump-21d` | +8.7% | +8.8% | +10.4% | +0.45 | −19.7% | 0.001 |
| `emotion-anger-jump-5d` | +8.7% | +9.2% | +10.7% | +0.46 | −18.1% | 0.001 |
| `emotion-anger-jump-21d` | +7.2% | +8.5% | +10.2% | +0.45 | −18.7% | 0.001 |
| `emotion-disgust-jump-5d` | +6.2% | +6.5% | +8.5% | +0.34 | −19.2% | 0.000 |
| `emotion-disgust-jump-21d` | +12.0% | +12.0% | +13.8% | +0.69 | −17.4% | 0.004 |
| `emotion-sadness-jump-5d` | +8.1% | +8.8% | +10.3% | +0.42 | −20.1% | 0.001 |
| `emotion-sadness-jump-21d` | +10.7% | +10.5% | +12.4% | +0.56 | −19.8% | 0.003 |
| `emotion-joy-jump-5d` | −24.6% | −24.6% | −26.1% | −2.27 | −68.9% | 0.000 |
| `emotion-joy-jump-21d` | −17.9% | −18.1% | −19.3% | −1.78 | −56.7% | 0.000 |
| `emotion-anticipation-jump-5d` | −24.6% | −25.6% | −26.3% | −2.30 | −70.3% | 0.000 |
| `emotion-anticipation-jump-21d` | −17.4% | −17.9% | −19.1% | −1.78 | −56.8% | 0.000 |
| `emotion-surprise-jump-5d` | +4.0% | +4.6% | +6.6% | +0.21 | −21.0% | 0.000 |
| `emotion-surprise-jump-21d` | +9.9% | +10.1% | +11.9% | +0.55 | −19.3% | 0.002 |

**The net returns are before UK tax on gains and dividends (#3964).** The abstract and the contributions say that the 14 strategies were evaluated after Interactive Brokers fees, range-estimated spreads and UK tax. The harness applies UK tax only to a strategy's excess over a benchmark, as in the verdict's check, and only to the strategies that never sell short. The net returns, Sharpe ratios and drawdowns in this paper and in Table A1, and those of `SPY`, are after costs and before that tax. Each dividend is net of the tax withheld at source. No number changes, and all 14 strategies are still rejected.

### 2026-12-26

**A rerun with better news counts for five companies keeps each verdict (#4316).** GDELT often writes a company's name in another way than the project's registry did. For example, it cuts "Bank of America Corp" to "america corp". So the news series of five stocks missed almost all of their articles: Bank of America, T-Mobile, Cognizant, Booking and SLB. We labelled a sample of the articles for each candidate name, and kept each name with a precision of at least 0.9 ([analysis](../../docs/analyses/gdelt-company-names.md)). Issue #4316 then read GDELT's archive again from January 2023. Up to 26 December 2026, Bank of America has 93,316 mentions, against 1,444 before. SLB has 11,712, against 47.

We reran the 14 strategies on the new series, to 24 December 2026. Table A2 compares them with the project's earlier records, on the days that both share. The new news changes the return of a strategy by −2.8 to +1.4 percentage points a year. The five-day rules move the most. All 14 strategies are still rejected. The largest deflated Sharpe ratio is 0.006, over the family's 15 trials, and none passes StepM. So the main conclusion of this paper stands. The profiles, the replay at zero cost and the event study above were not run again, and they describe the first series.

**Table A2.** The 14 strategies after the rerun of 26 December 2026, net of costs. The first two columns are the return a year on the shared days, with the earlier and the new news series. The other columns are over the whole new test: 953 days for the five-day rules and 937 for the 21-day rules. `SPY` earned +19.6% and +18.5% a year over the two spans, with Sharpe ratios of +1.00 and +0.94.

| Strategy | Shared days, earlier news | Shared days, new news | Return a year | Sharpe | Max DD | DSR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `emotion-fear-jump-5d` | +7.9% | +5.1% | +5.4% | +0.13 | −17.9% | 0.000 |
| `emotion-fear-jump-21d` | +10.4% | +10.0% | +10.4% | +0.46 | −19.6% | 0.002 |
| `emotion-anger-jump-5d` | +10.5% | +8.2% | +8.7% | +0.34 | −18.6% | 0.001 |
| `emotion-anger-jump-21d` | +8.9% | +8.5% | +9.0% | +0.36 | −18.9% | 0.001 |
| `emotion-disgust-jump-5d` | +8.2% | +7.7% | +8.2% | +0.33 | −18.7% | 0.000 |
| `emotion-disgust-jump-21d` | +13.9% | +13.5% | +13.8% | +0.69 | −17.1% | 0.006 |
| `emotion-sadness-jump-5d` | +9.9% | +7.1% | +7.4% | +0.25 | −21.8% | 0.000 |
| `emotion-sadness-jump-21d` | +12.4% | +12.1% | +12.6% | +0.58 | −19.5% | 0.004 |
| `emotion-joy-jump-5d` | −26.4% | −25.2% | −25.3% | −2.22 | −68.0% | 0.000 |
| `emotion-joy-jump-21d` | −19.4% | −18.5% | −18.8% | −1.75 | −55.5% | 0.000 |
| `emotion-anticipation-jump-5d` | −26.5% | −25.2% | −25.3% | −2.22 | −68.6% | 0.000 |
| `emotion-anticipation-jump-21d` | −18.7% | −18.4% | −18.6% | −1.74 | −55.0% | 0.000 |
| `emotion-surprise-jump-5d` | +6.5% | +5.5% | +5.9% | +0.16 | −22.0% | 0.000 |
| `emotion-surprise-jump-21d` | +11.8% | +11.3% | +11.8% | +0.55 | −19.4% | 0.003 |
