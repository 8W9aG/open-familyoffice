# Weekly risk-adjusted dual momentum across bond ETFs

Draw `draw-1202071357`: an explore draw for a weekly strategy in the bonds market (the first weekly bond strategy in the registry). This thesis is committed before any test.

## The claim

At the start of each week, evaluate four liquid US fixed-income ETFs spanning aggregate bonds, intermediate Treasuries, long-duration Treasuries, and high-yield corporate credit (`AGG`, `IEF`, `HYG`, `TLT`). Retain only those with positive trailing 126-bar (six-month) total return, rank the qualifying funds by volatility-scaled six-month momentum (`return(price, 126) / volatility(price, 126)`), and hold up to the top two at 50% weight each, parking any remaining cash in three-month US Treasury bills (`DTB3`). Over the 2002–2026 bond cycle (spanning easing regimes, flights to safety, credit expansions, and the 2021–2023 inflation rate shock), combining cross-sectional volatility-adjusted momentum with an absolute trend filter should produce a higher net Sharpe ratio, a shallower maximum drawdown, and positive mean excess return after costs and UK tax over an equal-weight `1/N` buy-and-hold benchmark across the same four ETFs.

## The mechanism

Fixed-income returns are driven by two slow-moving, persistent macro factors — policy-rate / duration cycles (`TLT`, `IEF`, `AGG`) and corporate credit cycles (`HYG`, partially `AGG`) — that exhibit opposite behavior during flights to safety (Baele, Bekaert, Inghelbrecht & Wei 2020) and persistent medium-term trend behavior across both sovereign yields (Moskowitz, Ooi & Pedersen 2012; Asness, Moskowitz & Pedersen 2013) and corporate bonds (Jostova, Nikolova, Philipov & Stahel 2013):

- **Slow policy adjustment and institutional inertia:** Central banks adjust policy rates gradually over multi-quarter cycles, while insurers, pension funds, and bond-index mandates rebalance duration and credit risk slowly. That creates serial correlation in both duration returns and credit-spread changes.
- **Why volatility scaling matters across bond ETFs:** Long-duration Treasuries (`TLT`, roughly 14%–16% annual volatility) move three to four times as much per percentage-point yield shift as aggregate bonds (`AGG`, roughly 4%–5% volatility) or intermediate Treasuries (`IEF`, roughly 6%–7% volatility). Ranking by raw return mechanically biases selection toward `TLT` whenever rates fall slightly. Dividing six-month return by six-month daily return volatility puts all four segments on an equal risk-adjusted basis before selecting the top two.
- **Why the absolute trend gate (`return > 0`) and `cap: 0.5` matter:** During deflationary shocks or flights to safety, Treasuries (`TLT`, `IEF`) rise while high-yield credit (`HYG`) falls, so cross-sectional ranking rotates out of credit into duration. During inflation and tightening shocks (such as 2022), *both* duration and credit sell off simultaneously; the absolute filter and 50% per-slot cap allow the book to step partly or fully into three-month Treasury bills rather than forcing exposure to losing bond segments.
- **Why weekly rebalancing:** Rate-shock pivots and credit flights to safety unfold over days and weeks rather than waiting for month-end, while the six-month lookback keeps weekly signal changes infrequent so trading costs remain low.

Those who lose to the rule are passive fixed-income holders who remain fully exposed to long-duration Treasuries through multi-year tightening cycles or to high-yield credit through widening recessions.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (reviewed in `docs/literature/value-momentum-everywhere.md`).
- Jostova, G., Nikolova, S., Philipov, A. and Stahel, C. W. (2013). Momentum in corporate bond returns. *Review of Financial Studies* 26(7), 1649–1693. <https://doi.org/10.1093/rfs/hht022>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Baele, L., Bekaert, G., Inghelbrecht, K. and Wei, M. (2020). Flights to safety. *Review of Financial Studies* 33(2), 689–746. <https://doi.org/10.1093/rfs/hhz055>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 126-bar (six-month) window, weekly cadence, top-two selection, and 50% slot cap are un-tuned design choices fixed before testing.

## The exact rule

- Tickers: `AGG` (iShares Core U.S. Aggregate Bond ETF), `IEF` (iShares 7–10 Year Treasury Bond ETF), `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF), and `TLT` (iShares 20+ Year Treasury Bond ETF), daily bars from Yahoo Finance (split- and dividend-adjusted as known at each date).
- Horizon: `weekly`. The rule acts once each week on daily bars.
- Parameters: `window: 126`, `zero: 0`, `top: 2`, `cap: 0.5`.
- Signal (`score`): `ratio(return(price, window), volatility(price, window))` — trailing six-month total return divided by trailing six-month daily return volatility.
- Condition (`when`): `return(price, window) > $zero` — only bond ETFs with positive trailing six-month total return are eligible.
- Sizing: `weights: equal`, `side: long`, `top: top`, `cap: cap` (50% each in the top two qualifying bond ETFs; 50% bond / 50% three-month Treasury bills when only one qualifies; 100% three-month Treasury bills when none qualifies).
- Benchmark: the default `1/N` equal-weight buy-and-hold portfolio across the four bond ETFs (`AGG`, `IEF`, `HYG`, `TLT`).

## The result expected, and what refutes it

Expected: a shallower maximum drawdown than `1/N` across the four bond ETFs (especially during the 2021–2023 rate-hiking drawdown), a higher net Sharpe ratio than `1/N`, positive mean excess return over `1/N` after IBKR costs and UK tax, deflated Sharpe ratio at or above 0.95, and trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass). In a gross weekly decomposition, selected bond slots should outperform deselected (negative-trend or lower-ranked) bond slots and avoid the steepest drawdowns during tightening regimes.

Refuted if mean excess return over `1/N` after costs and UK tax is at or below zero, if net Sharpe fails to beat `1/N`, if DSR fails 0.95, if weekly trading costs exceed Carver's one-third limit, or if gross forward weekly returns of qualifying top-two bond ETFs fail to beat `1/N` before costs (indicating that six-month bond momentum does not persist at a weekly horizon across these four ETFs).
