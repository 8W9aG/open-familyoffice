# How much wider the S&P 100 spreads can be before a verdict changes (#2363)

#2302 gives each S&P 100 stock one quoted spread from 2013 on (`registry/README.md`, *Its quoted spreads*). It is the stock's median daily quoted spread in the SEC's file for 2013. One value can't follow a crisis, a day with news, or a stock whose price moved far since 2013. This study doesn't measure those spreads. It asks how much wider every spread must be before a verdict changes.

## Decisions

**No verdict depends on a spread within the range of the evidence.** Six of the eight passing strategies still pass at 32 times their 2013 quotes, the largest multiple tried. `sp100-attention` passes up to 5.5 times and `pead-sp100-sue` up to 4.5 times. Each of the 28 rejected strategies is still rejected with no spread on these stocks at all. So no write-up changes its verdict. Each of the two that change below 32 times states its multiple. A measured spread for each month waits for a dataset of quotes (#2403).

## The method

`scripts/spread_breakeven.py` runs a strategy on a copy of the registry in which each quote from #2302 is multiplied by k. Nothing else changes. It evaluates the strategy at the time of its own record, so it reads the same data. A run at k = 1 comes first, and the search stops if its verdict is not the record's.

- **A candidate or a paper trade:** k doubles from 2 until the verdict is `rejected`, up to 32. Then k is bisected until the two ends differ by 10% or less.
- **A rejected strategy:** k = 0 runs first. If the strategy is still rejected with no spread on these stocks, its verdict doesn't depend on the spread.

The runs are in [spread-breakeven.jsonl](spread-breakeven.jsonl), one line a strategy. A family member's DSR reads the other members' records at k = 1.

## Each strategy

| Strategy | Verdict at 1× | Median quote | Verdict changes at | Sharpe, DSR at last k |
| --- | --- | --- | --- | --- |
| `accruals-sp100` | paper trade | 2.77 bp | above 32× | +0.95, 1.000 at 32× |
| `asset-growth-sp100` | candidate | 2.77 bp | above 32× | +0.57, 0.990 at 32× |
| `greenwald-epv-sp100` | candidate | 2.77 bp | above 32× | +0.44, 0.961 at 32× |
| `gross-profitability-sp100` | candidate | 2.77 bp | above 32× | +0.73, 0.998 at 32× |
| `insider-open-market-buyers` | candidate | 2.76 bp | above 32× | +0.52, 0.980 at 32× |
| `pead-sp100-sue` | candidate | 2.77 bp | 5× (holds at 4.5×) | +0.63, 0.951 at 4.5× |
| `sp100-attention` | candidate | 2.76 bp | 6× (holds at 5.5×) | +0.53, 0.956 at 5.5× |
| `sp100-momentum-12-1` | candidate | 2.77 bp | above 32× | +0.45, 0.972 at 32× |
| `emotion-anger-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | +0.38, 0.001 at 0× |
| `emotion-anger-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | +0.54, 0.003 at 0× |
| `emotion-anticipation-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | -1.70, 0.000 at 0× |
| `emotion-anticipation-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | -2.06, 0.000 at 0× |
| `emotion-disgust-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | +0.71, 0.008 at 0× |
| `emotion-disgust-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | +0.42, 0.001 at 0× |
| `emotion-fear-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | +0.47, 0.002 at 0× |
| `emotion-fear-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | +0.28, 0.000 at 0× |
| `emotion-joy-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | -1.74, 0.000 at 0× |
| `emotion-joy-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | -2.10, 0.000 at 0× |
| `emotion-sadness-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | +0.59, 0.005 at 0× |
| `emotion-sadness-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | +0.54, 0.003 at 0× |
| `emotion-surprise-jump-21d` | rejected | 2.77 bp | never: rejected at 0× | +0.57, 0.004 at 0× |
| `emotion-surprise-jump-5d` | rejected | 2.77 bp | never: rejected at 0× | +0.28, 0.000 at 0× |
| `graham-defensive` | rejected | 2.77 bp | never: rejected at 0× | -0.04, 0.091 at 0× |
| `graham-defensive-count` | rejected | 2.77 bp | never: rejected at 0× | +0.68, 0.840 at 0× |
| `graham-defensive-eight` | rejected | 2.77 bp | never: rejected at 0× | +0.73, 0.878 at 0× |
| `graham-record-yield-momentum` | rejected | 2.77 bp | never: rejected at 0× | +0.55, 0.714 at 0× |
| `har-news-vol-managed-open` | rejected | 2.77 bp | never: rejected at 0× | +0.44, 0.764 at 0× |
| `har-vol-managed-open` | rejected | 2.77 bp | never: rejected at 0× | +0.43, 0.762 at 0× |
| `insider-net-buyers` | rejected | 2.76 bp | never: rejected at 0× | +0.43, 0.932 at 0× |
| `lazy-prices-sp100` | rejected | 2.76 bp | never: rejected at 0× | -0.32, 0.084 at 0× |
| `narrative-dcf-sp100` | rejected | 2.21 bp | never: rejected at 0× | +0.31, 0.791 at 0× |
| `pead-sp100-next-announcement` | rejected | 2.77 bp | never: rejected at 0× | +0.12, 0.380 at 0× |
| `piotroski-f-score-5-vs-4-long-short-sp100` | rejected | 2.77 bp | never: rejected at 0× | -0.33, 0.000 at 0× |
| `piotroski-f-score-long-short-sp100` | rejected | 2.77 bp | never: rejected at 0× | n/a, n/a at 0× |
| `piotroski-f-score-sp100` | rejected | 2.77 bp | never: rejected at 0× | +0.21, 0.208 at 0× |
| `sp100-weekly-reversal` | rejected | 2.77 bp | never: rejected at 0× | -3.88, 0.000 at 0× |

The median quote is over the strategy's own stocks. The last k is the last multiple the search tried. For a strategy that changes, it is where the verdict still holds.

## What it shows

- **Most passing strategies trade too little for the spread to matter.** At 32 times, `gross-profitability-sp100`'s Sharpe ratio falls only from +0.76 to +0.73, and `accruals-sp100` stays a paper trade. In #2302's runs, these books turned over 0.5% to 3% of their value a rebalance.
- **`sp100-attention` is the most exposed, as #2363 expected.** It swaps its ten names each week. Its Sharpe ratio falls from +0.72 at 1 times to +0.53 at 5.5 times, and its DSR from 0.989 to 0.956. At 6 times, the DSR is 0.950, and the strategy is rejected. Its stocks' median quote is 2.76 bp. So the verdict changes at about 15 to 17 bp a stock, in every month of the ten years.
- **`pead-sp100-sue` is close to its DSR level at any spread.** Its DSR is 0.956 at 1 times. Its Sharpe ratio falls slowly (+0.65 at 1 times, +0.61 at 8 times), but a small fall takes the DSR under 0.95. That happens at 5 times, about 14 bp a stock.
- **The evidence puts a crisis well below these multiples.** [Baig and others (2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7381907) study S&P 500 stocks each day from 13 January to 17 April 2020. That span holds the crash of March 2020. In their Table 1, the mean relative quoted spread is 4 bp, the 75th percentile 5 bp and the largest 32 bp. That mean is about 1.5 times the SEC's 2013 median of 2.5 bp. Hagströmer (2019) puts the mean of December 2015 at 3.55 bp.
- **The emotion rules fail for reasons other than the spread.** With no spread on these stocks, the best of the 14 has a DSR of 0.008.

## Limits

- **One multiple for every stock and month.** A crisis is a few weeks in ten years, so a uniform k is a strict test of a crisis. But it is not a test of the weeks that one rule trades. If `sp100-attention`'s stocks had spreads 6 times their 2013 quote in the weeks it buys them, every week, it would be rejected. Spreads widen on news, and the rule buys on attention, so this can't be ruled out without quotes.
- **No tick floor.** A stock whose price fell far since 2013 pays a larger share of its price for a one-cent spread. Yahoo's closes are adjusted for splits, so the price that sets the tick is not known here. #2403 holds this.
- **The DSR of a family reads the other members at k = 1.** For `pead-sp100-sue`, a family of 2, the other member's returns don't change with k. A real widening would change them too, and this search doesn't model that.
- **The evidence on 2020 is pooled over four months.** Baig and others give no month-by-month figure, so the peak of March 2020 is above their mean. Their largest firm-day, 32 bp, is about 12 times the 2013 median.
