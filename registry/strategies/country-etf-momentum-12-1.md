# Country fund momentum, 12 months less the last, rebalanced monthly

Draw `draw-1209062834`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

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
