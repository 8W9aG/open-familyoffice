## In brief

- **Claim:** Dual-momentum rotation between `SMH` and long Treasuries (`TLT`) exploits their negative correlation during deflationary drawdowns (Moskowitz et al., 2012).
- **Rule:** Monthly, hold the stronger of `SMH` or `TLT` by 126-day return at 20% target vol when its 126-day return is positive; else bills.
- **Result:** +6.10%/yr, Sharpe +0.346, DD −50.27%, DSR 0.961 over 6,532 days; candidate.

## Thesis

`SMH` and `TLT` carry a −0.222 full-sample daily correlation. Rotating monthly into whichever asset leads on 126-day momentum—and stepping into Treasury bills when both fall—tests whether bond duration cushions semiconductor busts without surrendering bull-market upside.

## Result

From `2001-01-03` to `2026-12-23` (6,532 trading days), `smh-tlt-barbell-rotation` returned +6.10%/yr at 17.63% volatility (Sharpe +0.346, Sortino +0.487, max drawdown −50.27%, DSR 0.961), earning a `candidate` verdict. It beat equal-weight `{SMH, TLT}` pre-2009 (+0.029 vs. +0.010) and cut max drawdown by 9.1 percentage points (−50.27% vs. −59.39%) across 17 trades while invested 79.4% of days, but trailed `1/N` post-2009 (+0.648 vs. +0.921).

## Caveats

- During the 2022 inflation shock, both `SMH` and `TLT` fell together and their correlation approached zero (−0.010 in 2026).
- Maximum drawdown (−50.27%) remains steep for a bond-hedged barbell.
