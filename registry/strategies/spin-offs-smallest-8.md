# The eight smallest spin-offs

Draw `draw-1204142317`: a revision draw for a monthly strategy in the equities market, revising `spin-offs`. This thesis is committed before any test.

## In brief

- **Claim:** The spin-off premium is largest in the smallest spincos, which institutions must sell.
- **Rule:** Hold the eight spincos of lowest market value from 30 to 1,095 days after their distribution, in equal shares.
- **Result:** Sharpe +0.25 against buy-and-hold's +0.50 from 2009 to 2026, with a drawdown of 87% against 55%, after the fixes of #2311, #2532 and #2723; rejected.

## The claim

Greenblatt's forced-selling story says that the spin-off premium is largest where the forced selling is largest: in small spincos, which institutions and index funds sell because the spincos are too small for them to hold. So of the spincos that `spin-offs` holds, the eight with the lowest market value earn more than the rest, and more than the whole family.

## What failed before

The family has two members, and both are labelled *candidate*. With the 22 delisted spincos added (#970, #1352), neither passes StepM: neither has alpha against zero at a family-wise error of 10%.

- `spin-offs` holds every spinco from 30 to 1,095 days after its distribution, in equal shares. It earns 11.4% a year against 1/N's 11.8%, at a Sharpe ratio of 0.45 against 0.53. Its loading on the market is 0.98, and on SMB 0.53. Its Carhart alpha is 4.0% a year, with a standard error of 4.1%.
- `spin-offs-capped-2y` holds each spinco from 60 to 730 days, capped at 20%. It earns 9.7% a year, and it fails `excess after costs and tax`.

So the family's return is mostly the market and small-stock beta. Neither member chose spincos by the mechanism that the sources give. Both held every spinco in the window. `docs/literature/spinoff-returns.md` names the signal that a rule can date for Greenblatt's story: a spinco that is small. This revision tests that signal, and changes nothing else in `spin-offs`'s rule.

## The mechanism

A holder of the parent gets spinco shares that it did not choose. An index fund must sell a spinco that is not in its index. A fund with a minimum market value must sell a spinco below it. These holders sell whatever the price, so the price falls below its value. The sellers lose to the buyer. The smaller the spinco, the more of its holders must sell, and the fewer analysts and funds buy it. So the mispricing is largest, and lasts longest, in the smallest spincos.

Cusatis, Miles and Woolridge (1993) give the other story: the excess comes from the spincos that bidders take over. Their section 3.2 regression finds size and relative size not significant, in 146 spin-offs to 1988. So that source predicts no gain from this rule.

## The sources

- Greenblatt, J. (1997). *You Can Be a Stock Market Genius*, chapter 3 (reviewed in `docs/literature/stock-market-genius.md`). Institutions sell a spinco that is too small or outside their index. Chapter 2 holds "six or eight stocks". The book states no sample end. It was published in 1997. All of this test's data is after 1997, so all of it is out of sample.
- Cusatis, P. J., Miles, J. A. and Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. *Journal of Financial Economics* 33(3), 293–311 (reviewed in `docs/literature/spinoff-returns.md`). Its sample ends in 1988, and it was published in 1993. It found size not significant.

## The exact rule

- Tickers: the same 92 spincos as `spin-offs`. Each gets a `sec-xbrl` source with its CIK, which its ticker id gives.
- Datasets: `sec-edgar` / `spin-offs`.
- Horizon: `monthly`.
- Parameters: `entry_days: 30`, `exit_days: 1095`, `one: 1`, `holdings: 8`.
- Condition (`when`): `since(distribution) >= entry_days and since(distribution) <= exit_days`, as in `spin-offs`.
- Score: `1 / (price × shares outstanding)`, as `ratio(ratio(one, price), filed(shares_outstanding))`. That is 1 over the market value, so the highest score is the smallest spinco. Shares outstanding is the `dei:EntityCommonStockSharesOutstanding` value on the cover of the spinco's last 10-K or 10-Q, as filed by then.
- Sizing: `weights: equal`, `side: long`, `top: holdings`. It holds the eight smallest qualifying spincos in equal shares. When fewer than eight qualify, it holds all of them in equal shares, as `spin-offs` does. When none qualify, the capital earns the bill rate.
- A spinco is not held until its first 10-K or 10-Q with a share count. That is usually its first 10-Q, one to three months after the distribution.
- Benchmark: the default, buy-and-hold and 1/N of the 92 spincos.

## The result expected, and what refutes it

Expected: a higher Sharpe ratio than `spin-offs` (0.45) and 1/N (0.53), a positive mean excess after costs and tax, and a higher loading on SMB with a Carhart alpha above `spin-offs`'s 4.0% a year. The forced-selling story holds if the eight smallest beat the family.

Refuted: if the Sharpe ratio is at or below `spin-offs`'s 0.45, or if the mean excess after costs and tax is at or below zero. A higher return with no rise in alpha refutes the mechanism but not the return: it would be the small-stock premium, not forced selling.

## The result

The test: `scripts/backtest.py spin-offs-smallest-8`, on the 92 spincos' daily closes, `sec-edgar/spin-offs` distribution dates, and each spinco's `shares_outstanding` from `sec-xbrl`, from 2009-06-02 to 2026-12-04 (4,406 periods). The run starts in 2009 because no spinco has an XBRL share count before then. Four spincos have no share count at all (CIKs 1564708, 1784254, 1903382 and 2067876), so this rule never holds them. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs.

**Verdict label: candidate** (rejected since #2311: see the note at the end). The look-ahead oracle, the deflated Sharpe ratio (DSR 0.975 against 0.95, over 3 trials), position (mean gross exposure 96%) and trading speed (costs take 12% of the Sharpe ratio before costs) passed. Two checks failed: **StepM** does not reject zero alpha at a 10% family-wise error, and **excess after costs and tax** is −0.000056 a period. The mean excess over SPY is +0.000033 a period.

| Metric | This rule, net | Buy and hold | 1/N | `spin-offs`, net, the same span |
| --- | --- | --- | --- | --- |
| A year | +12.1% | +15.1% | +9.6% | +10.5% |
| Volatility | 29.7% | 19.4% | | |
| Sharpe ratio | +0.48 | +0.75 | +0.49 | +0.45 |
| Max drawdown | −73.6% | −43.2% | −57.4% | −60.1% |

The buy-and-hold benchmark starts on 2009-06-01 and holds only the six spincos priced then, so its Sharpe ratio of 0.75 is the return of a few older spincos such as Rockwell Collins (`benchmark tickers` warning). 1/N rebalances across the spincos that trade, and is the fairer comparison.

The factor fits (Carhart, daily):

| | This rule | `spin-offs` (2001 to 2026) |
| --- | --- | --- |
| Alpha a year | +2.7% (standard error 5.2%) | +4.0% (4.1%) |
| Market | 0.91 | 0.97 |
| SMB | 0.63 | 0.49 |
| HML | 0.34 | 0.31 |
| Momentum | −0.19 | −0.07 |

**Did the thesis hold? No.** The rule earned more than `spin-offs` over the same span, +12.1% a year against +10.5%, and its Sharpe ratio was a little higher, 0.48 against 0.45. But its mean excess after costs and tax is below zero, which the thesis named as a refutation. The extra return came with more small-stock beta (SMB 0.63 against 0.49) and less alpha (2.7% against 4.0% a year, neither significant). So the eight smallest spincos earned the small-stock premium, not a forced-selling premium. Both drawdowns bottomed on 2023-10-27, and this rule's was deeper, at 74% against 60%: eight small stocks hold more risk than the whole cohort. This agrees with Cusatis, Miles and Woolridge (1993), who found size not significant.

## What it did without

- **The parent's size.** Greenblatt's signal is a spinco small against its parent, or a parent in the S&P 500 and a spinco not. The rule reads only the spinco's own market value, because no dataset here links a spinco to its parent's size or index membership.
- **Share counts before 2009.** XBRL starts in 2009, so the run loses the seven spincos from 2001 to 2008. Since #2311, the filed share count is on the basis of the close, so a later split no longer changes a spinco's market value.
- **The delisted spincos that neither source keeps (#231).** Four spincos have no prices, and Yahoo and Alpha Vantage may miss others.

## Literature issues opened

None. Both sources are reviewed in `docs/literature/stock-market-genius.md` and `docs/literature/spinoff-returns.md`.

**Note, 2026-12-09 (#2311): rerun with no split look-ahead, now rejected.** Before the fix, a back-filled close carried later splits, but the filed share count did not. So a spinco that split later had too small a market value before the split, and the rule ranked it among the smallest. The rerun gives +5.7% a year and a Sharpe ratio of +0.28, with a drawdown of 79%. The DSR is 0.790, under 0.95, so the verdict is now rejected. The run before the fix gave +12.1%, +0.48 and a DSR of 0.975. The result line and the verdict above are from that run.

**Note, 2026-12-10 (#2532): rerun with no share count below one million, still rejected.** In their first filings, five spincos had a cover-page share count of 0, 100 or 1,000, such as CIK 1872789 in 2022. Such a count gave a market value a thousandth or less of the true one. So the rule ranked the spinco among the eight smallest. `sec-xbrl` now leaves out such a count, and a spinco then has no market value until a filing gives a true count. The rerun gives +4.0% a year and a Sharpe ratio of +0.23, with a drawdown of 82%, and a DSR of 0.687. On the same data, the code before the fix gave +5.7%, +0.29 and a drawdown of 79%. So the placeholder counts added about 1.7 points a year.

**Note, 2026-12-31 (#2723): rerun with the share counts of companies with several classes, still rejected.** SEC's company-facts file omits a cover count that has a share class. So the rule had no market value for News Corp, MediaCo, Bluerock Homes and Versant, and could never hold them. It had only one filing's count for PJT Partners and Rafael. The counts now come from the filings' cover pages. The return goes from +3.2% to +3.9% a year, the Sharpe ratio from +0.22 to +0.25, and the drawdown from 84% to 87%.
