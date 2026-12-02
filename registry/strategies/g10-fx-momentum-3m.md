# Three-month time-series currency momentum across seven G10 FX pairs

Draw `draw-1202081023`: an explore draw for a monthly strategy in the FX market. This thesis is committed before any test.

## The claim

At the start of each month, evaluate all seven major G10 US dollar currency pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`). Go long each pair whose trailing 63-bar (three-month) spot return is positive and short each pair whose trailing 63-bar spot return is negative (`side: sign`), weighted inversely by trailing 63-bar daily return volatility and scaled to unit gross exposure. Because `side: sign` is invariant to quote direction, the rule always holds the appreciating currency against the depreciating currency across both `XXXUSD` and `USDXXX` conventions, earning both spot moves and exact point-in-time three-month OECD interest-rate carry (`#1081`, `#1130`) on top of three-month US Treasury bill collateral (`DTB3`). Over 2003–2026, three-month volatility-weighted momentum across all seven G10 pairs should diversify single-pair noise, keep turnover lower than one-month formation, and earn positive net excess return after spreads over three-month Treasury bills (`benchmark: cash`).

## The mechanism

Currency momentum arises from slow macroeconomic and monetary-policy adjustment across developed economies (Okunev & White 2003; Menkhoff, Sarno, Schmeling & Schrimpf 2012; Moskowitz, Ooi & Pedersen 2012):

- **Gradual monetary-policy divergence and sticky capital flows:** Central banks (the Federal Reserve, ECB, Bank of Japan, Bank of England, RBA, RBNZ, Bank of Canada, and SNB) move policy rates in multi-quarter cycles rather than single jumps, and international portfolio rebalancing, corporate hedging, and central-bank FX interventions adjust slowly around those cycles. That produces medium-term serial correlation in exchange-rate trends.
- **Why three-month formation (`window: 63`) and monthly rebalancing:** Menkhoff et al. (2012, reviewed in `docs/literature/currency-momentum.md`) document currency momentum at 1- to 12-month formation horizons, noting that one-month formation (`MOM(1,1)`) incurs over 70% monthly turnover and erodes sharply under spreads on developed currencies (Table A.13). Widening formation to three months (`63` trading days) targets multi-month central-bank and macro trends while cutting monthly turnover roughly in half.
- **Why all seven G10 majors with inverse-volatility sizing:** Earlier single-pair FX tests in this registry (`eurusd-carry`, `eurusd-real-value`, `eurusd-real-value-band`) suffered from single-pair concentration. Expanding to all seven major G10 USD pairs (registering `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF` alongside `EURUSD` and `USDJPY`, each wired to its already-registered OECD three-month interbank rate) diversifies currency-specific shocks, while 63-day inverse-volatility weights prevent higher-volatility commodity currencies (`AUD`, `NZD`) from dominating lower-volatility majors (`EUR`, `CAD`, `CHF`).

Those who lose to the rule are slow-moving central-bank intervention desks, unhedged international investors, and corporate treasuries that adjust currency exposures with a lag as rate differentials and growth trends shift.

## The sources

- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Currency momentum strategies. *Journal of Financial Economics* 106(3), 660–684 (reviewed in `docs/literature/currency-momentum.md`, which explicitly notes that developed-currency momentum after spreads is historically thin — 1.56%–3.83%/yr gross and 0.79%/yr net on 15 developed currencies — making this a genuinely uncertain empirical test in the 2003–2026 sample).
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Okunev, J. and White, D. (2003). Do momentum-based strategies still work in foreign currency markets? *Journal of Financial and Quantitative Analysis* 38(2), 425–447. <https://doi.org/10.2307/4126758>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 63-bar (three-month) formation and volatility window and the seven-pair G10 USD universe are un-tuned standard choices fixed before testing.

## The exact rule

- Tickers: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF`, daily Yahoo Finance spot series (`EURUSD=X`, `USDJPY=X`, `GBPUSD=X`, `AUDUSD=X`, `NZDUSD=X`, `USDCAD=X`, `USDCHF=X`), each carrying its FRED OECD three-month base and quote interbank rates (`IR3TIB01*`) for point-in-time FX carry (#1081, #1130).
- Horizon: `monthly`. The rule acts at the start of each month on daily bars.
- Parameters: `window: 63`.
- Signal (`score`): `return(price, window)` — trailing 63-bar (three-month) spot return of each pair.
- Sizing: `weights: inverse_volatility`, `side: sign`, `window: window` (long pairs with positive three-month spot return, short pairs with negative three-month spot return, sized inversely to 63-bar daily volatility and scaled to unit gross notional; idle cash earns `DTB3` on the full book because FX forwards post no capital).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: consistent with `docs/literature/currency-momentum.md`'s sober developed-market prior, modest positive excess return over `cash` before costs (roughly +1% to +3%/yr across spot plus carry), moderate monthly turnover (under 50% a rebalance), trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass), positive net excess return over `cash`, and DSR at or above 0.95. Note that because `side: sign` takes short positions, the harness's UK tax module does not cover short legs and reports net returns before tax.

Refuted if mean excess return over `cash` after costs is at or below zero, if DSR fails 0.95, if spread costs exceed Carver's one-third limit (noting that pairs without a quoted spread use daily range-based spread estimates, so we will decompose gross spot + carry separately from estimated spreads), or if gross three-month FX momentum returns across the seven G10 pairs fail to beat zero before costs over 2003–2026.
