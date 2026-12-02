# SPY intraday momentum with penultimate-hour confirmation

Draw `draw-1202051654`: a revise draw for `spy-intraday-momentum` (`strategies`, `equities`, `hourly`). This thesis is committed before any test.

## The claim

At 15:30 New York time (the close of the 14:30 hourly bar), hold `SPY` long over the final half-hour (`15:30` to `16:00`) when both the first-bar return (`r_1`, previous day's last close to `10:30`) and the penultimate-hour return (`r_12`, `14:30` to `15:30`) are positive, hold `SPY` short over the final half-hour when both are negative, and hold three-month Treasury bills whenever the two signals disagree or outside the final half-hour.

This revision directly addresses two failures of `spy-intraday-momentum` (`candidate`, +3.22%/yr net vs +17.47%/yr `SPY`, `sharpe, excess = −0.0085`, failed `excess after costs and tax` at −0.000081/period, failed `trading speed` with costs taking 43% of gross Sharpe):

1. Requiring `r_1` and `r_12` to agree in sign (Gao, Han, Li & Zhou 2018's joint confirmation rule, which lifted $R^2$ from 1.6% to 2.6% in their sample) cuts daily round-trip trades roughly in half, bringing trading costs inside Carver's one-third limit and concentrating exposure on higher-conviction intraday momentum days.
2. Setting `benchmark: cash` evaluates a short-duration, long/short timing rule (~5% mean gross exposure) against its actual opportunity cost (three-month Treasury bills), while still requiring positive net alpha above cash — a hurdle `spy-intraday-momentum` failed (+3.22%/yr vs ~4.4% cash).

## The mechanism

Gao, Han, Li and Zhou (2018) attribute market intraday momentum to two channels: infrequent institutional rebalancing and late informed trading near the closing auction. In their primary test on `SPY` (`1993–2013`), predicting the last half-hour (`r_13`) from the first half-hour (`r_1`) alone yielded $R^2 = 1.6\%$, while adding the penultimate half-hour (`r_12`) raised $R^2$ to 2.6%. Their second timing rule trades only when `r_1` and `r_12` have the same sign.

In `spy-intraday-momentum`, trading every single afternoon regardless of afternoon confirmation incurred 252 round trips per year, eating 43% of the gross Sharpe ratio and leaving net return (+3.22%/yr) below the risk-free bill rate (~4.4%/yr). Filtering for days when afternoon order flow (`14:30–15:30`) confirms the morning impulse (`prev close → 10:30`) skips conflicted days where morning news has already reversed, cutting round-trip costs roughly in half and testing whether the remaining high-conviction half-hours generate genuine positive net excess return above three-month Treasury bills out of sample in `2024–2026`.

## The sources

- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics*, 129(2), 394–414. Reviewed in full in `docs/literature/market-intraday-momentum.md` (specifically the joint `r_1` and `r_12` same-sign timing rule and the market-neutral benchmark note).
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in full in `docs/literature/post-publication-decay.md` (predicting post-publication decay on 2024–2026 out-of-sample data).
- `spy-intraday-momentum` (this registry): the prior trial using `r_1` alone against `SPY` buy-and-hold.
- Parameters (`first_bar: 5`, `one: 1`, `entry_start: 14.5`, `entry_end: 15`, `zero: 0`) are un-tuned structural clock/lag constants inherited directly from `spy-intraday-momentum`.

## The exact rule

- Ticker: `SPY`, Yahoo Finance hourly bars (`NYSE Arca`, regulated).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `first_bar: 5`, `one: 1`, `entry_start: 14.5`, `entry_end: 15`, `zero: 0`.
- Signal (`score`): `return(lag(price, first_bar), one)` (the first-bar return from previous day's last close to `10:30`).
- Condition (`when`): `clock(America/New_York) >= $entry_start` and `clock(America/New_York) < $entry_end` (the `14:30` bar, entering at `15:30` for the `15:30–16:00` bar) AND (`score > $zero` and `return(price, one) > $zero`, OR `score < $zero` and `return(price, one) < $zero`).
- Sizing: `weights: equal`, `side: sign` (+100% `SPY` when both returns are positive, −100% `SPY` when both are negative, 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: cutting daily round trips roughly in half should bring trading costs inside Carver's one-third limit (`trading speed` pass), raise annualised net return above three-month Treasury bills (`excess after costs and tax > 0` against `cash`), and achieve a higher gross and net Sharpe ratio over cash than `spy-intraday-momentum` (−0.0085 per-period excess Sharpe), while passing `DSR` (0.95).

Refuted if mean excess return over `cash` after costs is at or below zero, if `DSR` fails 0.95, if costs still exceed Carver's one-third limit, or if the gross last-half-hour directional return on confirmed days (`r_1` and `r_12` same sign) is zero or negative in `2024–2026` (confirming that intraday momentum in `SPY` has decayed out of sample even on confirmed days).
