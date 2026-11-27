# This project's priorities

The `next-issue` skill reads this file. It states the project's north star and what each priority means here.

The north star: find strategies and portfolios that hold up. They cover many markets and horizons, from quarterly to hourly, and both quantitative and qualitative domains. Rock-solid evaluation, then paper trading, confirms each one. The project hill-climbs a downside risk-return metric, such as the Sortino ratio, together with capital efficiency. Both are measured after costs, and after tax under a named tax regime.

The first research area is evaluation itself: how to tell a real edge from noise and overfitting. Until the evaluation system exists, work on it comes before work on new strategies.

- **urgent:** it breaks CI, a release, the site's build, or a running paper trade.
- **high:** an evaluation can pass a wrong result. Examples are look-ahead or point-in-time leakage, missing costs or tax, survivorship, or no multiple-testing correction. Also high: a literature review that the current research question rests on, and work that the evaluation system needs before a strategy can be judged.
- **low:** nice to have, such as a new market or dataset that no open research question needs yet.
