# Disgust jump in news, 21-day long (#966)

Pre-registered trial of the `#966` / `#1986` market-psychology family (`emotion-fear-jump-5d`, 14 trials). The hypothesis was fixed in `docs/emotions.md` on 2026-12-02 before any history or return was read.

## In brief

- **Claim:** A 2 SD jump in a stock's GDELT disgust score predicts a long return over 21 trading days.
- **Rule:** Each day, hold equal long weights in stocks with a disgust jump above 2 SD in the past 21 trading days.
- **Result:** Sharpe +0.69 against buy-and-hold's +0.94 from 2023 to 2026, with a drawdown of 17% against 19%; rejected.

## The claim

When news coverage of a company shows an abnormal jump in disgust words, overreaction to offensive conduct reverses after the jump. Pooling every triggered stock into an equal-weighted daily portfolio should beat SPY after trading costs over 21 trading days (one month).

## The mechanism

GDELT's Global Knowledge Graph counts emotion words per 1,000 words across articles naming each company every 15 minutes (`open_familyoffice/data/macro/emotions.py`). A day's score is public at the start of the next UTC day, and a jump occurs when the score exceeds its trailing 60 mention-day mean by more than 2 standard deviations. Days without mentions have no score, so news gaps do not create false jumps.

## The sources

- `docs/emotions.md`, *The hypotheses (#966)*, registered on 2026-12-02 before any return was read.
- Tetlock (2007), *Giving content to investor sentiment*, and Mohammad and Turney (2013), the NRC emotion lexicon (`docs/literature/tetlock-media-sentiment.md`, `docs/literature/nrc-emotion-lexicon.md`).

## The exact rule

- Universe: the 132 S&P 100 equities with GDELT history since 2023-01-01 (`sp100-attention` without `GOOG` and the seven `#2007` tickers `JNJ, PG, MCD, LOW, T, CPB, MMM`).
- Horizon: daily.
- Signal: `sum(gt(emotion(disgust), $z), hold) > $zero`, with `z: 2` and `hold: 21`.
- Sizing: holds equal long weights across triggered stocks, sitting in three-month US Treasury bills (`DTB3`) when no stock triggers.
- Benchmark: `SPY`.
- Family: `emotion-fear-jump-5d` (14 pre-registered trials across seven emotions and two horizons).

## The result expected, and what refutes it

Expected: a positive excess return over SPY after costs if news-driven disgust spikes misprice large US stocks.

Refuted if the strategy fails StepM on alpha at 10% family-wise error across the 14 trials, fails the 0.95 deflated Sharpe ratio bar, or trails SPY net of costs.

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 935 days that both records share, the net return a year is +13.48%, against +13.85% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +13.8% and the Sharpe ratio is +0.69, against +18.5% and +0.94 for buy-and-hold. The DSR is 0.006 over 15 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 930 days that both records share, the net return a year is +11.96%, against +11.99% before. The test now ends on 2026-12-22. Over the whole test, the return a year is +13.8% and the Sharpe ratio is +0.69, against +18.0% and +0.91 for buy-and-hold. The DSR is 0.004 over 15 trials. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 35.7% of the starting capital, against 58.8% before. The Sharpe ratio is +0.68, against +0.23, and the return a year is 13.9%, against 7.0%. Buy-and-hold has a Sharpe ratio of +0.86. The DSR is 0.007 over 14 trials, against 0.000. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test ran on Yahoo Finance daily prices and GDELT 15-minute emotion counts from 2023-04-03 to 2026-12-07 (924 daily periods), with IBKR US stock costs, range-estimated spreads, idle cash at `DTB3`, and before UK tax, with open positions not sold at the end.

**Verdict: rejected.** The look-ahead oracle passed. DSR 0.000 against the level 0.95, over 14 trial(s). StepM on alpha at a family-wise error of 10% does not reject it against zero. Mean excess over SPY was -4.34 bp per day (t = -3.05).

| Metric | Strategy (net) | SPY (buy and hold) |
| --- | --- | --- |
| Total return | +28.0% | +82.1% |
| Return a year | +6.9% | +17.7% |
| Volatility | 13.9% | 14.9% |
| Sharpe ratio | +0.23 | +0.86 |
| Maximum drawdown | -18.5% | -18.4% |

- **Costs and turnover:** total costs were 58.5% of starting capital, with 7.3% daily turnover. its costs take 64% of its Sharpe ratio before costs, over Carver's limit of a third.
- **Exposure and efficiency:** mean gross exposure was 100.0%, time in market was 100.0%, capital efficiency was +3.1%, and benchmark beta was +0.85.
- **Deflated Sharpe ratio and factor alpha:** DSR was 0.000 over 14 trials. Annualised FF5 + momentum alpha was -9.24% ± 1.80% (t = -5.12, R² = 0.922).

**What the result means.** Pooling 132 large US stocks after a 2 SD disgust jump keeps the portfolio invested nearly every day (100.0% of sessions), so it carries almost full equity market exposure (+0.85 beta to SPY) while paying heavy daily turnover (7.3% per day). Neither gross timing nor net excess survives costs against SPY. The full cross-family analysis and pre-cost decomposition appear in the market-psychology paper (`#812`).

## What it did without

- The seven `#2007` tickers (`JNJ, PG, MCD, LOW, T, CPB, MMM`) whose historical GDELT back-fill is tracked separately.
- Smaller, less liquid stocks where behavioural literature finds stronger attention and sentiment effects.
- Quoted bid-ask spreads of each month. The harness uses one quoted spread from 2013 for each stock (#2302).
