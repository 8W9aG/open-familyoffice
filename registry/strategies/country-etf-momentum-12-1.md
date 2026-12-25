# Country fund momentum, 12 months less the last, rebalanced monthly

Draw `draw-1209062834`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** Country funds with the highest return from 12 months to 1 month before keep beating the other country funds.
- **Rule:** At the start of each month, hold the 13 of the 39 registered country funds with the highest return from 252 to 21 bars before, in equal weights.
- **Result:** Sharpe +0.27 against the benchmark's +0.33 from 1997 to 2026, with a drawdown of 62% against 62%; rejected.

## The claim

Among the 39 registered single-country equity funds, those with the highest return from 12 months to 1 month before keep beating the others over the next month. A book that holds the top third of them, in equal weights, beats equal weights in all 39 after costs and UK tax.

## The mechanism

Asness, Moskowitz and Pedersen (2013) find momentum in each of eight asset classes, country equity indices among them. Their explanation is that investors react late to news, and that the late reaction moves prices for months. A country's index aggregates many firms, so news about its economy, its currency or its politics can take months to be priced in full. The investors who lose to the rule are those who hold the country weights of a cap-weighted or a fixed index, and those who sell a country fund that has risen.

The last month is skipped because single-stock and index returns reverse over one month (short-term reversal), and that reversal works against momentum.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Its data end in July 2011, and it was published in June 2013. Its country sample is 18 developed-market equity index futures from 1978.
- The idea comes from the research report `docs/tickers/EIDO.md`, with `data_through: 2026-12-07`. That report read the full history of the country funds up to that day. The skill's rule (#1342) treats an idea from a report as found with hindsight. So the spec sets `source` with `sample_end: 2026-12-07`, and the test has no span after the source that counts as out of sample. The split at July 2011, the paper's own sample end, is reported in the write-up as a second view.

## The exact rule

- Tickers: the 39 registered country funds, every ticker in `registry/tickers/` with a `team:` field. ARGT, ECH, EDEN, EFNL, EIDO, EIRL, ENOR, ENZL, EPHE, EPOL, EPU, EWA, EWD, EWG, EWH, EWI, EWJ, EWK, EWL, EWM, EWN, EWO, EWP, EWQ, EWU, EWW, EWY, EWZ, EZA, GREK, INDA, KSA, KWT, MCHI, QAT, THD, TUR, UAE, VNM. A fund is ranked only once it has 252 bars, so the universe grows from the 1996 iShares funds to all 39.
- Horizon: `monthly`.
- Parameters: `lookback: 231`, `skip: 21`, `holdings: 13`.
- Score: `return(lag(price, skip), lookback)`, the return from 252 bars to 21 bars before.
- Sizing: `weights: equal`, `side: long`, `top: holdings`. No absolute-momentum gate: the book is always fully invested in 13 funds, or in all of them when fewer than 13 have a score.
- Benchmark: the default, `1/N` of the same 39 funds bought and held.
- Thirteen is a third of the full 39. In the early years, with about 20 funds, 13 is about two thirds, so the test is weaker there. The grammar's `top` takes a count, not a share.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the equal-weight book's, a positive mean excess return over it after costs and tax, and trading costs under a third of the gross Sharpe ratio, since the book trades once a month.

Refuted if the mean excess return over equal weights in the same funds is not above zero after costs and UK tax, or if StepM does not reject zero alpha, or if the deflated Sharpe ratio fails.

## The result

The test: `scripts/backtest.py country-etf-momentum-12-1`, on Yahoo Finance daily bars for the 39 funds from 1997-04-02 to 2026-12-08 (7,469 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle, position, UK tax, regulated venues and trading speed passed. Three gating checks failed: the deflated Sharpe ratio (DSR 0.935 against 0.95, over 1 trial), StepM (it doesn't reject zero alpha at a 10% family-wise error) and excess after costs and tax (−0.000024 a period against equal weights bought and held).

| Metric | Strategy, net | Equal weights in the 39, bought and held |
| --- | --- | --- |
| A year | +6.0% | +6.5% |
| Volatility | 20.7% | 20.7% |
| Sharpe ratio | +0.28 | +0.30 |
| Max drawdown | −62.4% | −63.1% |

Costs were 13% of the gross Sharpe ratio, well inside Carver's third: a monthly book of country funds is cheap to trade. The book's beta to the benchmark is 0.96, and its loading on the US momentum factor is small (+0.07 in Carhart's model). Its Carhart alpha is −3.4% a year (standard error 2.0%).

**The thesis did not hold.** The 13 top funds earned no more than all 39 after costs and tax.

**Before and after the paper's sample.** The spec's `source` sets the sample end at the report's `data_through`, 2026-12-07, as the hindsight rule asks, so the record has no span after it. The split at the paper's own sample end, July 2011, from the record's net series, with Sharpe ratios on the excess over bills:

| Span | Periods | Strategy Sharpe | Equal-weight Sharpe | Excess over equal weights a year | t |
| --- | --- | --- | --- | --- | --- |
| 1997-04 to 2011-07 | 3,607 | +0.36 | +0.29 | +1.7% | +1.42 |
| 2011-08 to 2026-12 | 3,862 | +0.19 | +0.32 | −2.4% | −1.48 |

The edge had the paper's sign in its own sample, though it was not significant there. After the paper's data, it reversed. This fits McLean and Pontiff's finding that anomalies shrink after publication (`docs/literature/post-publication-decay.md`). The paper's own country momentum factor had a Sharpe ratio of 0.63 (its Table I), but that is a long-short book over 18 developed-market futures. This rule is long only, against equal weights, so it keeps only about half of that spread.

## What it had to do without

- **A short and mixed universe.** Yahoo's bars for the first 15 funds start on 1996-03-18. EWY and EWZ follow in 2000 and EZA in 2003, and the other 21 funds start from 2007 to 2020 (KWT). So from 1997 to 2001 the book held 13 of 15 funds, and the test there was close to equal weights. It held a third of the universe only from 2015, when KSA made 38 funds. Many of the later funds (KWT, QAT, UAE, KSA, GREK, ARGT) are small, frontier or emerging markets that the paper's 18 developed-market futures did not include.
- **Funds, not index futures.** The paper used futures, which have no dividend tax and lower costs. The funds pay their own fees and withholding taxes.
- **No volatility scaling.** The paper weights the countries by ranked momentum signal and scales by volatility. This rule holds the top third in equal weights.

## Wanted

- **Country index total returns before 1996** (MSCI, paid): the paper's own sample from 1978, for a test with a longer span in sample. See `wanted` in the YAML.

## Literature issues

None opened. The thesis's main source, Asness, Moskowitz and Pedersen (2013), is reviewed in `docs/literature/value-momentum-everywhere.md`.
