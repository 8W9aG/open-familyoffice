# Does the reverse of a losing strategy make money? (#2267)

A rejected strategy that loses money suggests a trade: hold its opposite. This study screens every rejected price strategy in `backtests/` for a reverse that makes money after costs. It runs no new trial. It read the records on 2026-12-18. Records added since then aren't in it.

## Decisions

**No reverse is worth a test.** Of 470 screened strategies, 4 pass the screen. None has a deflated Sharpe ratio (DSR) near 0.95 when the 470 screens count as trials. With the variance from the median absolute deviation, the best DSR is 0.19. And 7 strategies have a loss before costs that would be significant at 5% with its sign flipped. With no signal at all, about 12 of 470 would show that by chance. So the losses look like noise and costs, not a signal with the wrong sign. No reversed strategy goes in the registry, and no issue starts a forward test.

## The method

`scripts/reversal_screen.py` reads each record. For each period it takes the net return r, the bill return b, and the trading cost d in return units (`Run.drags`).

- **The signal before costs.** The cash, 1 − Σw, earns the bill. So the position's excess over the bills before costs is E = r + d − b. That is Σw(r_asset − b).
- **The reverse.** It holds −w and pays the same costs. Before any borrow fee, its excess after costs is −E − d. Its sum is Σb − Σr − 2Σd.
- **A candidate.** E's t-statistic is at or below −1.96, and the reverse's summed excess after costs is above zero.

The record doesn't store Σd. The script gets it in three ways:

| Source | Records | How |
| --- | --- | --- |
| The *trading speed* check (#391) | 435 | The check gives s = Σd / (Σr + Σd), so Σd = s·Σr / (1 − s). It rounds s to 1%, so the script keeps the interval that the rounding allows. |
| The simulation cache (#3196) | 19 | When the sum before costs isn't positive, the check gives no share. 17 of these were rerun at their records' own times (`scripts/backtest.py --as-of record`) to fill the cache. Up to 0.1% of periods may differ from the record, because the data source revised the last few bars. |
| Bounds | 16 | Σd is at least the costs in currency over the highest wealth, and at most −Σr. Each of these 16 fails the screen even at the low end. |

A first try divided the costs in currency by the mean wealth. That is badly wrong for a rule that lost all its capital, because its costs in currency stop when its wealth is near zero.

**Left out: 186 betting and contract records** (92 football, 67 Kalshi, 26 Polymarket, 1 Dixon–Coles). The reverse of a back bet is a lay at another price. The reverse of buying YES is buying NO at its own ask. So their reverse isn't −w of the same return (#3489).

**The selection.** We decided this before we computed any reversed Sharpe ratio. The flips are one new family, "reversals", and its trial count is every strategy screened: 470. The variance of the trials' Sharpe ratios comes from the 470 reverses' Sharpe ratios a year, because the records have different period lengths. That standard deviation is 4.66, because the reverses that costs ruin have Sharpe ratios near −10. So SR₀, the best Sharpe ratio expected by luck, is 14.1 a year. A second variance, (1.4826 × the median absolute deviation)², gives a standard deviation of 0.58 and an SR₀ of 1.76 a year. The script computes the DSR with both.

**Held-out time.** Every record ends on or after 2026-12-14. So no data after a backtest's end exists yet. Any split inside the history was already seen when the strategy was chosen, because its loss is why it was chosen. A candidate that passed the DSR would get a forward test from its spec's date. None passed.

## The screen

| | Records |
| --- | --- |
| Screened | 470 |
| E's mean below zero | 103 |
| E's t-statistic at or below −1.96 | 7 |
| … whose reverse also clears the costs (candidates) | 4 |
| Undecided | 0 |

The 3 that are significant but whose reverse doesn't clear the costs are `emotion-joy-jump-5d`, `spy-intraday-momentum` and `spy-intraday-momentum-confirm`.

The runs are in [reversal-screen.jsonl](reversal-screen.jsonl), one line a record.

## The candidates

The reverse's figures are after its costs, before any borrow fee, over the bills.

| Strategy | Periods (years) | E a period | t | Σd | Reverse's summed excess | … a year | Reverse's Sharpe a year | DSR (plain, median-based) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `gold-futures-weekend-gap-reversal` | 13,820 hours (2.4) | −0.14 bp | −2.02 | 0.012 | +0.186 | +7.7% | +1.22 | 0.000, 0.187 |
| `usdjpy-gotobi-tokyo-fix` | 17,269 hours (2.8) | −0.025 bp | −2.42 | 0.021 | +0.021 to +0.023 | +0.8% | +0.75 | 0.000, 0.036 |
| `gbp-uk-equity-rebalancing` | 5,968 days (23.0) | −1.83 bp | −2.44 | 0.120 | +0.974 | +4.2% | +0.45 | 0.000, 0.000 |
| `emotion-joy-jump-21d` | 929 days (3.7) | −5.82 bp | −2.00 | 0.332 | +0.209 | +5.6% | +0.40 | 0.000, 0.004 |

"A year" is the summed excess over the years, not compounded.

**What each reverse needs.**

- **`gold-futures-weekend-gap-reversal`** trades with the weekend gap in micro gold futures (MGC), not against it. A short future has no borrow fee, and the margin is the same on both sides (#1129). Its 49 trades have a mean of −0.40% before costs, and 47% of them gain. The sample is about 100 weekends of Yahoo's hourly bars. That is the shortest history here, and it gives the highest Sharpe ratio.
- **`usdjpy-gotobi-tokyo-fix`** sells the dollar against the yen in the hour before the Tokyo fix on gotobi days. Ito and Yamada (2016) found the dollar rises in that hour. A currency short is symmetric. Its 148 one-hour trades have a mean of −2.95 bp before costs, and 43% of them gain. It holds the pair 0.9% of the time, so its excess is small.
- **`gbp-uk-equity-rebalancing`** is long or short GBPUSD each month. So its reverse is the same rule with the sign flipped, and needs no borrow. It is in the market in every month, so its trades count as one.
- **`emotion-joy-jump-21d`** sells short S&P 100 stocks after their GDELT joy score jumps. So its reverse is long those stocks, with no borrow. A long position in stocks from 2023 to 2026 earned the market's large return. So part of the reverse's +0.40 is the market, not the signal. Its 5-day sibling's reverse doesn't clear the costs.

## What would change this

- **A longer history.** Two of the four have about 2.5 years of hourly bars from Yahoo. A paid source of CME and currency bars (#1360) would give 20 years.
- **The betting records** (#3489).
- **The figures in the record.** The screen depends on the check's rounded text and on a local cache. #3488 asks the record to keep Σd and the reverse's figures, so that every rejected strategy reports its reversed signal as a standing step.
