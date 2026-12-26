# Tail sadness jump after a 5-day drop, 21-day buffered long

Revision of `emotion-sadness-jump-21d` (draw `draw-1215040202`) in the `#966` / `#1986` market-psychology family (`emotion-fear-jump-5d`, now 15 trials).

## In brief

- **Claim:** Extreme 3 SD GDELT sadness jumps paired with a 5-day price drop predict 21-day overreaction rebounds.
- **Rule:** Hold qualifying S&P 100 stocks equally for 21 trading days, capped at 10% each with a 25% trading buffer and idle cash in `DTB3` bills.
- **Result:** Sharpe +1.02 against SPY's +0.94 from 2023 to 2026, with a drawdown of 18% against 19%; rejected.

## The claim

In `emotion-sadness-jump-21d`, buying every S&P 100 stock after a 2 SD jump in GDELT sadness words for 21 trading days failed for three structural reasons:

1. **Diluted closet indexing:** the 2 SD trigger held an average of 76.6 of the 132 stocks and stayed 100.0% invested every session (SPY beta +0.89), turning an event thesis into an equal-weight market basket.
2. **Topical false positives:** general psychosocial sadness dictionaries (`wna sadness`, `liwc sadness`) spike on non-market stories even when the stock did not fall, diluting the hypothesised overreaction to a loss.
3. **Turnover drag:** constant `1/N` reshuffling across ~77 rotating stocks created 8.3% daily turnover, consuming 37.2% of starting capital and 40% of pre-cost Sharpe even under 2013 SEC quoted spreads (above Carver's one-third limit).

This revision tests whether restricting entries to **extreme** sadness jumps (above 3 SD) that coincide with an actual **5-day stock price drop**, capping each position at 10% (so idle capital earns `DTB3` bills rather than forcing full market beta), and applying a 25% trading buffer removes the turnover drag and isolates genuine overreaction rebounds over 21 trading days.

## The mechanism

GDELT's Global Knowledge Graph counts sadness words (`wna sadness`, `liwc sadness`) per 1,000 words across articles mentioning each company every 15 minutes (`open_familyoffice/data/macro/emotions.py`), with each UTC day's score public at 00:00 UTC the next day. A jump is the day's score minus its trailing 60 mention-day mean divided by its trailing 60 mention-day standard deviation.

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

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 935 days that both records share, the net return a year is +19.91%, against +20.03% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +20.3% and the Sharpe ratio is +1.02, against +18.5% and +0.94 for buy-and-hold. The DSR is 0.023 over 15 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 930 days that both records share, the net return a year is +18.09%, against +18.99% before. The test now ends on 2026-12-22. Over the whole test, the return a year is +20.3% and the Sharpe ratio is +1.01, against +18.0% and +0.91 for buy-and-hold. The DSR is 0.018 over 15 trials. The numbers below are from the earlier runs.

The test ran on Yahoo Finance daily prices and GDELT 15-minute emotion counts from 2023-04-03 to 2026-12-11 (928 daily periods), with IBKR US stock fees, 2013 SEC quoted spreads (`#2302`), idle cash at FRED `DTB3`, and UK capital gains tax (with open positions not sold at the end).

**Verdict: rejected.** The planted look-ahead oracle passed, `position` passed (95.4% mean gross exposure), `trading speed` passed (costs take 11% of pre-cost Sharpe, within Carver's one-third limit, down from 40% in `emotion-sadness-jump-21d`), and `pool candidate` passed (928 in-market periods, exposure-matched null p = 0.001 vs 0.05, in-market return +0.059% a period, in-market PSR 0.972 vs 0.95). Three gating checks failed:

- **Deflated Sharpe ratio:** DSR 0.027 against the 0.95 bar over 15 family trials (up from 0.005 over 14 trials in `emotion-sadness-jump-21d`).
- **StepM:** StepM on alpha at 10% family-wise error across the 15 trials does not reject against zero.
- **Excess after costs and tax (`#2948`):** after UK capital gains tax, excess daily Sharpe over SPY is -0.009330 a period and mean daily excess is -0.56 bp (-0.000056 a period). Because rotating 21-day holdings realises taxable gains each UK tax year while buy-and-hold SPY defers capital gains tax on unsold shares, realised tax erases the pre-tax excess.

| Metric | Strategy (net of costs, before CGT) | SPY (buy and hold) |
| --- | ---: | ---: |
| Total return | +94.6% | +78.7% |
| Return a year | +19.8% | +17.0% |
| Volatility | 15.8% | 15.3% |
| Sharpe ratio | +0.99 | +0.86 |
| Sortino ratio | +1.45 | +1.26 |
| Maximum drawdown | -17.6% | -18.8% |

- **Costs and turnover:** total trading costs fell to 12.4% of starting capital (down from 37.2% in `emotion-sadness-jump-21d`), taking 11% of pre-cost Sharpe (passing Carver's 1/3 threshold). Daily turnover was 13.9% per rebalance across a smaller, more concentrated set of names.
- **Exposure and efficiency:** mean gross exposure was 95.4%, time in market 100.0%, capital efficiency +15.5% (up from +7.3%), benchmark beta +0.85, and market beta +0.82 (+0.82 down, +0.81 up). Lag-1 excess-return autocorrelation was -0.06 (Ljung–Box p = 0.025).
- **Factor regressions:** annualised FF5 + momentum alpha swung from -3.53% ± 2.24% (`R² = 0.916`) in `emotion-sadness-jump-21d` to **+5.12% ± 3.93%** (`t = +1.30`, `R² = 0.747`, 899 periods, 29 left out; `Mkt-RF +0.90`, `SMB -0.02`, `HML +0.15`, `RMW -0.01`, `CMA +0.22`, `Mom -0.18`). Carhart four-factor alpha was +4.62% ± 4.01% (`R² = 0.736`). The negative momentum loading (-0.18) confirms the contrarian tilt of buying recent 5-day losers.
- **After the source (`#1342`):** all 928 periods fall after Tetlock (2007)'s sample end (`1999-09-17`), passing with a raw Sharpe ratio of +1.30 against the benchmark's +1.18 and mean daily excess of +0.010% (+0.95 bp/day). That pass reflects out-of-sample performance relative to Tetlock (2007), while the revision design itself saw the 2023–2026 family diagnostics of `emotion-sadness-jump-21d` and `papers/market-psychology/README.md` and is therefore evaluated inside the 15-trial family.

**Whether the thesis held.** Partially, but refuted on the formal bar. Requiring an extreme sadness jump (> 3 SD) confirmed by a 5-day price drop with a 10% position cap and 25% buffer fixed every operational failure of `emotion-sadness-jump-21d`: costs dropped by two-thirds (37.2% to 12.4% of capital, 40% to 11% of gross Sharpe), net annual return rose from +11.3% to +19.8% (beating SPY's +17.0%), net Sharpe rose from +0.51 to +0.99 (beating SPY's +0.86), FF5 + momentum alpha rose by +8.65 percentage points a year, and the strategy qualified as a shared-pool candidate (exposure-matched null p = 0.001, in-market PSR 0.972). Even so, it remains **rejected**: realised UK capital gains tax flips after-tax excess against buy-and-hold SPY slightly negative, and 928 trading days across 15 family trials cannot clear DSR 0.95 (0.027) or StepM at 10% family-wise error.

**Note (2026-12-26, #4282):** The old exposure null shifted an almost constant gross exposure, so it only said whether the rule beat its benchmark's mean (p = 0.001). Circular shifts of the weights put the rule's timing at the 70th percentile (p = 0.301). So the pool-candidate check changes from pass to fail. The verdict stays `rejected`.

## What it did without

- **Pre-2023 GDELT history:** the 2023–2026 sample covers none of the protocol's crisis windows (LTCM and Russia, the 2008 financial crisis, or the 2020 Covid crash), and the lower tail exponent (2.39 ± 0.35) warns that kurtosis-based standard errors may not hold.
- **Smaller and delisted stocks:** the universe is limited to 132 surviving S&P 100 equities, excluding smaller firms where behavioural sentiment literature finds stronger effects and omitting delisted losers.
- **The seven `#2007` tickers:** `JNJ, PG, MCD, LOW, T, CPB, MMM` lack 2023–2026 GDELT history.
- **Monthly time-varying spreads:** the harness uses static 2013 SEC median quoted spreads (`#2302`) rather than contemporaneous quotes during volatile news shocks.

Wanted datasets are recorded under `wanted` in `registry/strategies/emotion-sadness-tail-drop-21d.yaml` (pre-2023 GDELT backfill, survivorship-free small/mid-cap US equities with matched GDELT counts, and monthly quoted bid-ask spreads).

## Literature issues

No new literature issues were opened. Every cited source already has a review in `docs/literature/`: `tetlock-media-sentiment.md`, `nrc-emotion-lexicon.md`, `loughran-mcdonald-dictionaries.md`, `weekly-reversal-lehmann.md`, `contrarian-profits-overreaction.md`, and `trading-costs-anomalies.md`.
