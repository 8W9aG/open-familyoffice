# Do Actions Speak Louder Than Words?

## Citation

Refet S. Gürkaynak (Bilkent University), Brian Sack (Macroeconomic Advisers), and Eric Swanson (Federal Reserve Bank of San Francisco). "Do Actions Speak Louder Than Words? The Response of Asset Prices to Monetary Policy Actions and Statements." *International Journal of Central Banking*, Vol. 1, No. 1, pp. 55-93, May 2005. URL: <https://www.ijcb.org/journal/ijcb05q2a2.htm>. No public replication code accompanies the article.

## Status

**used** — Explains why 2-year Treasury yields and `VGSH` respond more strongly to FOMC forward-guidance statements ("path factor") than to surprise rate decisions ("target factor") (`docs/tickers/VGSH.md`).

## Read

Read on 2026-12-28 from published *International Journal of Central Banking* records and academic summaries. We did not read the full PDF tables or event-study appendices verbatim.

## Summary

- **Claim:** Two distinct factors drive market reactions to FOMC announcements. Central bank statements about future policy move 2-year and longer Treasury yields far more than immediate rate surprises.
- **Method:** High-frequency intraday event study around U.S. FOMC announcements using federal funds futures, Eurodollar futures, Treasury yields (2-year, 5-year, 10-year), and equity indices. Factor analysis decomposes surprises into an orthogonal "target factor" (current rate change) and "path factor" (future policy trajectory).
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Single-factor monetary model | Rejected by high-frequency FOMC announcement data |
| Target factor ("actions") | Dominates overnight and very near-term rates, then decays rapidly across maturities |
| Path factor ("words") | Drives the bulk of 2-year, 5-year, and 10-year Treasury yield responses via FOMC statements |
| Policy communication effect | Forward guidance changes asset prices even when the FOMC holds the current target rate unchanged |

## Where the claims go beyond the evidence

- **Pre-2005 communication regime.** The sample precedes the Federal Reserve's Summary of Economic Projections (dot plot) and post-2011 press conferences.
- **Intraday windows exclude multi-week drift.** Narrow announcement windows isolate immediate repricing but do not test slower macro trend following.
- **No trading strategy.** Unanticipated FOMC surprises are zero-mean by construction and cannot be traded ex ante without a forecasting edge.

## Use in this repo

- **Explains `VGSH`'s sensitivity to FOMC guidance.** With an average duration near 1.8 to 1.9 years, `VGSH` sits directly on the 2-year point of the curve where path-factor revisions dominate (`docs/tickers/VGSH.md`).
- **Interprets Q4 2026 rate moves.** Explains why `VGSH` repriced ahead of the December 9, 2026 25-bps hike as markets revised the 2027 rate path, then stabilized once the hike arrived.
- **Motivates trend and curve-rotation tests.** Persistent monetary policy cycles (easing vs tightening regimes) motivate testing trend-following and `VGSH`-versus-`TLT` duration switches.
