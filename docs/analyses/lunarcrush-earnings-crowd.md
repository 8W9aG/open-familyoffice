# Does LunarCrush's crowd data predict stocks after earnings?

LunarCrush published a file of 2,898 US earnings reports from January to June 2026 (`JoeVezzani/earnings-social-atlas` on GitHub). Each row gives social attention before and after the report, and the crowd's sentiment. The file is for research evaluation only, so this page gives results and no rows.

## Rules, written before any return was read

- **Sample.** Keep a report if its baseline is 500 daily interactions or more. The last close before entry must be USD 5 or more. The median daily volume of the 20 days before entry must be USD 2 million or more.
- **Returns.** Use our own adjusted closes, less SPY's return over the same days. The file's own drift column isn't used, because its first days overlap the sentiment window.
- **Entry after the report.** Enter at the first close that is three or more calendar days after the report date.
- **Groups.** Split each calendar month's reports into thirds. Buy one third and short the other, with equal weights.
- **Error.** Group the returns by the week of entry. The t-statistic is from the weekly means, weighted by the number of reports.

| Test | Buy | Short | Hold |
|---|---|---|---|
| 1 | highest sentiment after the report | lowest | 5 days |
| 2 | highest sentiment after the report | lowest | 20 days |
| 3 | highest attention after the report | lowest | 5 days |
| 4 | highest attention after the report | lowest | 20 days |
| 5 | reports with low attention, in the direction of the price move | reports with high attention, in the same direction | 20 days |
| 6 | high sentiment although the price fell | low sentiment although the price rose | 5 days |
| 7 | highest attention before the report, entered at the close before it | lowest | to the first close after the report date |

A test passes at a two-sided p-value below 0.7%, which is 5% divided by seven. It must also have the same sign in both seasons, and earn more than 0.4% for each pair after that sign. One half-year can only justify a request for more data. It can't prove a strategy.

## Result: no test passes

The run was on 2027-01-02, once. It kept 2,102 of the 2,898 reports. The cuts were 705 for a low baseline, 71 for price or volume, and 20 with no prices. Two of the kept reports have no return.

| Test | Spread | t | p | First season | Second season |
|---|---|---|---|---|---|
| 1 sentiment, 5 days | −0.29% | −1.17 | 0.25 | −0.25% | −0.27% |
| 2 sentiment, 20 days | −0.61% | −1.33 | 0.20 | −0.44% | −0.75% |
| 3 attention, 5 days | +0.09% | +0.19 | 0.85 | +0.10% | +0.10% |
| 4 attention, 20 days | +0.47% | +0.63 | 0.53 | +1.23% | −0.32% |
| 5 drift at low less high attention, 20 days | +0.19% | +0.27 | 0.79 | +0.22% | +0.17% |
| 6 sentiment against the price, 5 days | −0.74% | −1.34 | 0.19 | −1.40% | +0.04% |
| 7 attention before the report | +0.05% | +0.07 | 0.95 | +0.52% | −0.43% |

Costs aren't taken off. Six months is a short sample, so a small effect could hide in it. The sentiment tests lean the other way: the stocks that the crowd liked did a little worse. That agrees with `docs/literature/lunarcrush-social-spikes.md` on the branch of the LunarCrush reviews, which found no effect on stocks.

## The other repositories on GitHub

A search on 2027-01-02 found 107 repositories by name or description. Most are API wrappers, dashboards or alert bots. These trade or test something:

- **`nicolasbanados/lunarcrush-trading-bot`** was built for LunarCrush's internal trading competition. It trades coins on social spikes, rank jumps and score reversals, with borrowed money. Its own log of December 2025 records a "0% win rate analysis", then a pause at "-33% total loss".
- **`cyberjunky/3commas-cyber-bots`** (219 stars) gives a bot the coins with the best AltRank or Galaxy Score. We found no test of the ranks in its README.
- **`danilobatson/ai-trading-agent-gemini`** (546 stars) asks a language model for a buy or sell view. A search of its code found no backtest.
- **`vysb/BTC-Price-Prediction`** has notes that quote Sharpe ratios from 1.5 to 3.5. They read as a chatbot's answers, and no result file supports them in the lines we read.
