# AMD directional post-earnings drift

## In brief

- **Claim:** Holding `AMD` for 45 days after earnings only when the initial 3-day reaction is positive captures post-earnings drift.
- **Rule:** Hold `AMD` daily for 1,080 hours after Form 8-K Item 2.02 filings when trailing 3-day return is positive, else bills.
- **Result:** Sharpe +0.08 against `AMD`'s +0.41 from 1980 to 2026, with DSR 0.713; rejected.

## Thesis

- **Claim:** Holding `AMD` daily during the 45 calendar days following a Form 8-K Item 2.02 earnings release (`sec-edgar/2488`) only when trailing 3-day return is positive captures post-earnings drift while avoiding negative earnings shocks.
- **Mechanism:** Bernard and Thomas (1989) document post-earnings announcement drift as analysts gradually revise forecasts after earnings surprises. Filtering on positive 3-day price reaction aims to stay invested after positive beats and hold bills after misses.
- **Sources:** Bernard and Thomas (1989), *Post-Earnings-Announcement Drift* (`docs/literature/post-earnings-drift.md`, sample end 1986, published 1989), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Daily rebalance on `AMD`. Hold `AMD` long when within 1,080 hours after `sec-edgar/2488` and `return(price, 3) > 0`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to capture post-beat drift with low drawdown. Refuted if sparse 8-K coverage, daily 3-day whipsaws at 27.63 bp spread, and bill drag fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.743):** Over 1980-03-24 to 2026-12-22 (11,783 bars, 657 in market, 5.6% time in market), the rule returned **+4.52%/yr** net of costs and before UK tax at 12.4% volatility (**Sharpe +0.095**, Sortino +0.14, max drawdown **−50.5%**) against buy-and-hold `AMD`'s +11.65%/yr at 59.6% volatility (Sharpe +0.413, max drawdown −96.6%).
- **Thesis evaluation:** Refuted, mirroring `mu-post-earnings-drift`. The rule held `AMD` on only 5.6% of trading days, and daily 3-day return flips incurred repeated 27.63 bp spread costs while surrendering decades of equity compounding to Treasury bills.
