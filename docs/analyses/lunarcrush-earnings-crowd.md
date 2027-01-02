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
