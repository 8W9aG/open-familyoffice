# Anticipation jump in news, 5-day short (#966)

Pre-registered trial of the `#966` / `#1986` market-psychology family (`emotion-fear-jump-5d`, 14 trials). The hypothesis was fixed in `docs/emotions.md` on 2026-12-02 before any history or return was read.

## In brief

- **Claim:** A 2 SD jump in a stock's GDELT anticipation score predicts a short return over 5 trading days.
- **Rule:** Each day, sell short equal weights in stocks with a anticipation jump above 2 SD in the past 5 trading days.
- **Result:** Sharpe −2.36 against buy-and-hold's +1.00 from 2023 to 2026, with a drawdown of 71% against 19%; rejected.

## The claim

When news coverage of a company shows an abnormal jump in anticipation words, expectation is priced in before the event and fades. Pooling every triggered stock into an equal-weighted daily portfolio should beat SPY after trading costs over 5 trading days (one week).

## The mechanism

GDELT's Global Knowledge Graph counts emotion words per 1,000 words across articles naming each company every 15 minutes (`open_familyoffice/data/macro/emotions.py`). A day's score is public at the start of the next UTC day, and a jump occurs when the score exceeds its trailing 60 mention-day mean by more than 2 standard deviations. Days without mentions have no score, so news gaps do not create false jumps.

## The sources

- `docs/emotions.md`, *The hypotheses (#966)*, registered on 2026-12-02 before any return was read.
- Tetlock (2007), *Giving content to investor sentiment*, and Mohammad and Turney (2013), the NRC emotion lexicon (`docs/literature/tetlock-media-sentiment.md`, `docs/literature/nrc-emotion-lexicon.md`).

## The exact rule

- Universe: the 132 S&P 100 equities with GDELT history since 2023-01-01 (`sp100-attention` without `GOOG` and the seven `#2007` tickers `JNJ, PG, MCD, LOW, T, CPB, MMM`).
- Horizon: daily.
- Signal: `sum(gt(emotion(anticipation), $z), hold) > $zero`, with `z: 2` and `hold: 5`.
- Sizing: holds equal short weights summing to -1.0 gross across triggered stocks, sitting in three-month US Treasury bills (`DTB3`) when no stock triggers.
- Benchmark: `SPY`.
- Family: `emotion-fear-jump-5d` (14 pre-registered trials across seven emotions and two horizons).

## The result expected, and what refutes it

Expected: a positive excess return over SPY after costs if news-driven anticipation spikes misprice large US stocks.

Refuted if the strategy fails StepM on alpha at 10% family-wise error across the 14 trials, fails the 0.95 deflated Sharpe ratio bar, or trails SPY net of costs.

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 951 days that both records share, the net return a year is −25.15%, against −26.52% before. The test now ends on 2026-12-24. Over the whole test, the return a year is −25.3% and the Sharpe ratio is −2.22, against +19.6% and +1.00 for buy-and-hold. The DSR is 0.000 over 15 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 946 days that both records share, the net return a year is −25.60%, against −24.63% before. The test now ends on 2026-12-22. Over the whole test, the return a year is −26.3% and the Sharpe ratio is −2.30, against +19.2% and +0.98 for buy-and-hold. The DSR is 0.000 over 15 trials. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 35.4% of the starting capital, against 68.9% before. The Sharpe ratio is −2.21, against −4.70, and the return a year is −26.0%, against −49.5%. Buy-and-hold has a Sharpe ratio of +0.92. The DSR is 0.000 over 14 trials, against 0.000. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test ran on Yahoo Finance daily prices and GDELT 15-minute emotion counts from 2023-03-10 to 2026-12-07 (940 daily periods), with IBKR US stock costs, range-estimated spreads, idle cash at `DTB3`, and before tax, because UK tax rules here do not cover short positions, with a default 0.20% yearly borrow fee.

**Verdict: rejected.** The look-ahead oracle passed. DSR 0.000 against the level 0.95, over 14 trial(s). StepM on alpha at a family-wise error of 10% does not reject it against zero. Mean excess over SPY was -34.07 bp per day (t = -5.69).

| Metric | Strategy (net) | SPY (buy and hold) |
| --- | --- | --- |
| Total return | -92.3% | +90.8% |
| Return a year | -49.5% | +18.8% |
| Volatility | 15.3% | 14.9% |
| Sharpe ratio | -4.70 | +0.93 |
| Maximum drawdown | -92.6% | -18.4% |

- **Costs and turnover:** total costs were 68.9% of starting capital, with 35.2% daily turnover. its return before costs isn't positive, so its costs take all of its Sharpe ratio.
- **Exposure and efficiency:** mean gross exposure was 99.4%, time in market was 99.4%, capital efficiency was -72.1%, and benchmark beta was -0.87.
- **Deflated Sharpe ratio and factor alpha:** DSR was 0.000 over 14 trials. Annualised FF5 + momentum alpha was -57.65% ± 3.83% (t = -15.06, R² = 0.808).

**What the result means.** Pooling 132 large US stocks after a 2 SD anticipation jump keeps the portfolio invested nearly every day (99.4% of sessions), so it carries almost full equity market exposure (-0.87 beta to SPY) while paying heavy daily turnover (35.2% per day). Neither gross timing nor net excess survives costs against SPY. The full cross-family analysis and pre-cost decomposition appear in the market-psychology paper (`#812`).

## What it did without

- The seven `#2007` tickers (`JNJ, PG, MCD, LOW, T, CPB, MMM`) whose historical GDELT back-fill is tracked separately.
- Smaller, less liquid stocks where behavioural literature finds stronger attention and sentiment effects.
- Quoted bid-ask spreads of each month. The harness uses one quoted spread from 2013 for each stock (#2302).

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -25.29% to -26.83%, and the daily Sharpe ratio over bills went from -2.216 to -2.363. The data also changed between the two runs, so the correction is not the only cause. The figures above, other than those in the summary, are from earlier runs.
