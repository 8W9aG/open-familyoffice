# Greenwald's earnings power value against asset value on the S&P 100

A pre-registered single trial for `#806`, from `docs/literature/value-investing-graham-buffett.md`. All parameters were fixed before running the backtest.

## In brief

- **Claim:** Holding S&P 100 stocks priced well below the smaller of their earnings power value (EPV) and book value beats the universe.
- **Rule:** Each quarter, hold in equal shares every S&P 100 member whose price is at most 75% of `min(EPV, book value)` per share.
- **Result:** Sharpe +0.05 against buy-and-hold's +0.93 from 2011 to 2026, with a drawdown of 24% against 36%; rejected.

## The rule and pre-registered trial choices

- **Universe:** the 157 S&P 100 tickers of `graham-defensive`, gated by point-in-time `member(sp100) > 0`.
- **Asset value:** stockholders' equity (`equity`) and Graham's net current asset value (`current_assets - liabilities - preferred_stock`), each per share from `sec-xbrl` as filed. Reproduction cost beyond the balance sheet needs judgement and is left out.
- **Earnings power value (EPV):** 5-year mean of `operating_income * (1 - tax_rate) + depreciation - capex`, divided by `cost_of_capital` (`0.08`), bridged to equity via cash and short-term investments less debt, preferred stock and minority interest. Effective tax rate is `1 - net_income / pretax_income` bounded to `[0, 0.5]`, falling back to `0.25` when pretax income is non-positive or missing.
- **Signal:** hold long in equal shares every member with positive `floor = min(epv, book)` and `price / floor <= 0.75`, scored by discount `1 - price / floor`. Idle cash earns three-month Treasury bills (`DTB3`).
- **Trial choices (#7):** `cost_of_capital = 0.08` (the book shows 6%, 8% and 12%), `years = 5` (for EPV averaging and the 5-year franchise ROC check), `max_price_to_floor = 0.75`, and `near = 0.15` for the three-case report. Testing other rates or adding a franchise filter requires new recorded trials in the same family.

## Backtest result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 5.3% of the starting capital, against 49.8% before. The Sharpe ratio is +0.66, against +0.61, and the return a year is 17.5%, against 15.9%. Buy-and-hold has a Sharpe ratio of +0.81. The DSR is 0.995 over 1 trial, against 0.992. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py greenwald-epv-sp100 --verbose`, from 2011-04-04 to 2026-12-04 (3,942 periods, 1 trial): **`candidate`**.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | +913.2% | +1,149.1% | — |
| A year | +15.9% | +17.5% | +12.0% |
| Volatility | 28.0% | 20.2% | — |
| Sharpe ratio | +0.61 | +0.82 | +0.73 |
| Sortino ratio | +0.88 | +1.15 | — |
| Max drawdown | −47.8% | −33.1% | −38.2% |

- **Key metrics:** costs 49.8% of capital (4% of gross Sharpe), turnover 0.8% a rebalance, mean gross exposure 76.0%, time in market 76.0%, capital efficiency +22.4%, DSR 0.992 (over 1 trial against 0.95), beta 0.82 to the market (0.83 down, 0.80 up), excess over SPY +0.000126 a period.
- **Checks:** passed `look-ahead oracle`, `deflated Sharpe ratio`, `position`, `risk-free rate`, `tax`, `regulated venues`, `crisis windows`, `trading speed`, `competitor`, and `after the source` (all 3,942 periods follow the 2001 publication). Failed `StepM` (does not reject zero alpha at 10% FWER) and `excess after costs and tax` (−0.000088 a period vs 1/N).
- **Warnings:** `survivorship` fired (on 2011-04-04 only 93 of the S&P 100's about 100 members have prices here, so at least 7 are missing) and `tail exponent` fired (lower tail exponent 2.32 ± 0.17).
- **Reading:** The `candidate` verdict reflects positive risk-adjusted absolute returns over one trial, not skill over the benchmark. The screen trailed both buy-and-hold and 1/N in Sharpe ratio with a deeper drawdown (−47.8% vs −38.2%). Asset-value screens also pick distressed firms, so missing delistings flatter this backtest.

## S&P 100 `sec-xbrl` screen snapshot

Running `open-familyoffice greenwald` on the 157-ticker S&P 100 store at `R = 8%`, 5-year window, and ±15% near band scores **112** stocks (45 unscored are mainly financials lacking standard operating income or capex lines, or firms with fewer than five annual XBRL filings):

- **All 112 scored:** `below` = 35, `near` = 10, `above` = 67; 5-year franchise (`ROC > 8%` all 5 years) = 62.
- **Current 72 scored S&P 100 members:** `below` = 19, `near` = 7, `above` = 46; franchise = 40.
- **Net current asset value (NCAV):** 14 stocks have positive NCAV, and 0 trade below NCAV.
- **Current S&P 100 stocks at `P/Floor <= 0.75`:** 1 stock (`CMCSA`: price $24.45, book $44.85, EPV $113.82, case `above`, franchise `yes`, `P/Floor = 0.55x`).

## Limits and caveats

- **Survivorship bias:** Yahoo Finance omits delisted stocks, and asset-value screens concentrate in distressed names (#830).
- **Short XBRL history:** SEC XBRL filings start around 2009, leaving no pre-2011 history for a 5-year window.
- **Share-basis caveats:** Since #2311, `Data.filed` puts each filed share count on the basis of the close, so the earnings power per share reads no later split. Dual-class cover-page share counts and post-merger wholly-owned subsidiary filings (e.g. `DD.OLD`, `HNZ`) can distort per-share figures on departed tickers.
- **No reproduction cost:** Capitalizing intangible assets beyond book equity requires analyst judgement and is omitted.

**Note, 2026-12-09 (#2311): rerun with no split look-ahead, still a candidate.** Before the fix, a back-filled close carried later splits, but the filed share count did not. So the rule divided a total earnings power by too few shares, and a stock that split later looked cheap against its floor. The rerun gives +8.7% a year, a Sharpe ratio of +0.46 against 1/N's +0.69, and a DSR of 0.967. The run before the fix gave +17.5%, +0.66 and 0.995. The time in the market fell from 76% to 18%. So much of the earlier result came from the look-ahead. The verdict stays candidate, because the deflated Sharpe ratio passes. StepM, the excess after costs and tax, and the competitor still fail.

**Note, 2027-01-01 (#2782): rerun with the cash of companies that changed their tag, and the record is the same.** `sec-xbrl` read `cash` from one tag, so it had stopped years early for companies such as Baker Hughes and Danaher, and had gaps for others such as Intel. With the newer tags, the earnings power value changes for 17 companies, in 432 of the 5,980 pairs of a company and a quarter that the screen can score. The smaller of that value and book value changes in 99 of them. None of these changes takes a price across the limit of 75%, so the strategy holds the same stocks. A control run on the old data gives the same record too. The verdict stays candidate.

**Note, 2027-01-01 (#5132): rerun with the debt of companies that changed their tag, and now rejected.** `sec-xbrl` had no debt for General Motors, which owes more than $100 billion. So its earnings power looked about three times as large as it is, and the rule bought it. In five of the six periods when the rule held stocks, General Motors was cheap enough only because its debt was missing. With the debt, the rule holds stocks in one period, in 2016. The return goes from +8.6% to +1.7% a year, the Sharpe ratio from +0.45 to +0.05 against 1/N's +0.75, and the DSR from 0.962 to 0.575. The time in the market falls from 17% to 3%.

The rule also stops reading an income or an asset of years ago as today's. That alone changes no holding: the new debt without it gives the same returns. It leaves out companies that the snapshot above scores, such as Johnson & Johnson, whose operating income stops in 2014. A control on fresh data, with the old tags, gives the old record exactly.
