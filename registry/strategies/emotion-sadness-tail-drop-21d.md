# Tail sadness jump after a 5-day drop, 21-day buffered long

Revision of `emotion-sadness-jump-21d` (draw `draw-1215040202`) in the `#966` / `#1986` market-psychology family (`emotion-fear-jump-5d`, now 15 trials).

## The claim

In `emotion-sadness-jump-21d`, buying every S&P 100 stock after a 2 SD jump in GDELT sadness words for 21 trading days failed for three structural reasons:

1. **Diluted closet indexing:** the 2 SD trigger held an average of 76.6 of the 132 stocks and stayed 100.0% invested every session (SPY beta +0.89), turning an event thesis into an equal-weight market basket.
2. **Topical false positives:** general psychosocial sadness dictionaries (`wna sadness`, `liwc sadness`) spike on non-market stories even when the stock did not fall, diluting the hypothesised overreaction to a loss.
3. **Turnover drag:** constant `1/N` reshuffling across ~77 rotating stocks created 8.3% daily turnover, consuming 37.2% of starting capital and 40% of pre-cost Sharpe even under 2013 SEC quoted spreads (above Carver's one-third limit).

This revision tests whether restricting entries to **extreme** sadness jumps (above 3 SD) that coincide with an actual **5-day stock price drop**, capping each position at 10% (so idle capital earns `DTB3` bills rather than forcing full market beta), and applying a 25% trading buffer removes the turnover drag and isolates genuine overreaction rebounds over 21 trading days.

## The mechanism

GDELT's Global Knowledge Graph counts sadness words (`wna sadness`, `liwc sadness`) per 1,000 words across articles mentioning each company every 15 minutes (`open_familyoffice/emotions.py`), with each UTC day's score public at 00:00 UTC the next day. A jump is the day's score minus its trailing 60 mention-day mean divided by its trailing 60 mention-day standard deviation.

Why it should earn money, and who loses to it: when an extreme wave of sad or disappointed coverage coincides with an actual one-week sell-off, sentiment-sensitive and headline-reacting holders liquidate shares below fundamental value to avoid further regret. Patient liquidity providers who buy at the close after the jump becomes public and hold for 21 trading days collect the temporary price-pressure discount as coverage normalises and prices revert. The counterparty who loses is the investor selling into peak negative media framing after a weekly decline rather than waiting for fundamentals to settle.

Three design changes directly target what failed in `emotion-sadness-jump-21d`:

- **Tail selectivity (`z = 3`):** raises the jump bar from 2 SD to 3 SD so routine ~4% ticker-day fluctuations do not fill 60% of the universe.
- **Loss confirmation (`return(price, 5) < 0`):** filters out topical or industry-vocabulary sadness spikes (such as entertainment or general news stories noted by Loughran and McDonald, 2011) where no market sell-off occurred, restricting entries to actual losses as the `#966` mechanism posits.
- **Per-name cap and trading buffer (`cap = 0.10`, `buffer = 0.25`):** prevents single-name overconcentration when few stocks trigger, avoids forcing 100% equity exposure on quiet days, eliminates `1/k` reshuffling whenever fewer than 10 names are held, and suppresses small daily weight trims when more than 10 names are held (following Novy-Marx and Velikov, 2016).

## The sources

- **Main academic source:** Paul C. Tetlock (2007), "Giving Content to Investor Sentiment: The Role of Media in the Stock Market", *The Journal of Finance* 62(3), pp. 1139–1168 (`docs/literature/tetlock-media-sentiment.md`). Sample end: **1999-09-17** (January 2, 1984 to September 17, 1999). Published: **2007-05-08** (online; June 2007 print issue). Documents media pessimism predicting temporary downward pressure and subsequent reversal, reverse causality from lagged returns to media tone, and sensitivity of daily trading rules to transaction costs.
- **Pre-registered family and prior unit:** `docs/emotions.md` (*The hypotheses (#966)*, registered 2026-12-02), `registry/strategies/emotion-sadness-jump-21d.md`, and `papers/market-psychology/README.md` (published 2026-12-08, data through 2026-12-07). Because this revision was designed after reading the family's 2023–2026 diagnostics, it is an in-sample revision counted as trial 15 of `emotion-fear-jump-5d`, even though the entire 2023–2026 sample sits after Tetlock (2007).
- **Lexicons and domain noise:** Tim Loughran and Bill McDonald (2011), *When Is a Liability Not a Liability?* (`docs/literature/loughran-mcdonald-dictionaries.md`, sample end 2008-12-31, published 2011); Saif M. Mohammad and Peter D. Turney (2013), *Crowdsourcing a Word–Emotion Association Lexicon* (`docs/literature/nrc-emotion-lexicon.md`, published 2013).
- **Short-term reversal after price drops:** Bruce N. Lehmann (1990), *Fads, Martingales, and Market Efficiency* (`docs/literature/weekly-reversal-lehmann.md`, sample end 1986-12-31, published 1990); Andrew W. Lo and A. Craig MacKinlay (1990), *When Are Contrarian Profits Due to Stock Market Overreaction?* (`docs/literature/contrarian-profits-overreaction.md`, sample end 1987-12-31, published 1990).
- **Turnover and trading-cost mitigation:** Robert Novy-Marx and Mihail Velikov (2016), *A Taxonomy of Anomalies and Their Trading Costs* (`docs/literature/trading-costs-anomalies.md`, sample end 2012-12-31, published 2016).

## What the dependency graph says

Across all 17 equities in this 132-stock universe that have ticker research reports in `docs/tickers/` (`AAPL`, `ABBV`, `ALL`, `APA`, `CHTR`, `DIS`, `EMR`, `ETR`, `FDX`, `HPQ`, `LMT`, `MSFT`, `NSC`, `PFE`, `SCHW`, `SLB`, and `SPG`), Section 4 reports that the latest dependency graph build (`registry/graphs/all.json`, as of 2026-12-08) has no usable edge targeting those tickers. Furthermore, `papers/market-psychology/README.md` records that no GDELT emotion return edge was added to the dependency graph. This thesis therefore uses no dependency graph edge.

## The exact rule

- **Universe:** the same 132 S&P 100 equities with GDELT history since 2023-01-01 as `emotion-sadness-jump-21d` (`sp100-attention` excluding `GOOG` and the seven `#2007` tickers `JNJ, PG, MCD, LOW, T, CPB, MMM`).
- **Horizon:** daily.
- **Parameters:** `z: 3`, `drop_window: 5`, `hold: 21`, `cap: 0.1`, `buffer: 0.25`, `zero: 0`, `one: 1`.
- **Score:** `$one`.
- **When:** `sum(and(gt(emotion(sadness), $z), lt(return(price, drop_window), $zero)), hold) > $zero`. A stock is held for 21 trading days starting at the first close after a sadness jump strictly above 3 SD becomes public, provided its trailing 5-trading-day close-to-close return on that jump bar is strictly negative.
- **Sizing:** equal long weights across qualifying stocks, capped at 10% per stock (`cap: 0.1`, with unallocated cash earning `DTB3` bills), with a 25% trading buffer (`buffer: 0.25`) that keeps a held weight unchanged when its target moves by at most 25% of the current weight.
- **Benchmark:** `SPY`.
- **Family:** `emotion-fear-jump-5d` (15 trials in all, revising `emotion-sadness-jump-21d`).

## The result expected, and what refutes it

**Expected:** materially lower daily turnover and cost drag than `emotion-sadness-jump-21d` (bringing cost share of pre-cost Sharpe below Carver's one-third limit), lower market beta through partial cash allocation, and a positive net Sharpe ratio advantage over SPY if extreme sadness jumps accompanying price sell-offs capture genuine large-cap overreaction.

**Refuted if:** the strategy fails the 0.95 deflated Sharpe ratio bar over the 15-trial family, fails StepM on alpha at 10% family-wise error, trails SPY on excess Sharpe after IBKR fees, 2013 quoted spreads, and UK tax, or still shows negative excess return after Tetlock (2007)'s sample end (`1999-09-17`).
