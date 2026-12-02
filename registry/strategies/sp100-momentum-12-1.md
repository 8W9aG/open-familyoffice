# S&P 100 cross-sectional 12-1 momentum

Draw `draw-1202054007`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

## The claim

At the start of each month, hold in equal shares the top 10 point-in-time S&P 100 members (`member(sp100) > 0`) ranked by trailing 12-month price return skipping the most recent month (`return(lag(price, 21), 231)`).

Following Jegadeesh and Titman (1993), Asness, Moskowitz and Pedersen (2013), and Gray and Vogel (2016), cross-sectional 12-1 equity momentum exploits investor underreaction to medium-term fundamental news and institutional career-risk limits to arbitrage. Holding the top decile of S&P 100 stocks on a monthly rebalance should outperform `1/N` buy-and-hold of the same S&P 100 universe on net CAGR and Sharpe ratio after IBKR costs and UK tax, while keeping monthly turnover and costs within Carver's one-third limit.

## The mechanism

Cross-sectional equity momentum (buying past 12-month winners while skipping the most recent month to avoid 1-month microstructure and liquidity reversal) is among the longest-documented asset-pricing anomalies:

1. **Behavioural underreaction and slow information diffusion.** Investors anchor on prior beliefs and update too slowly to persistent cash-flow improvements, causing relative winners to continue outperforming over 3- to 12-month horizons (Jegadeesh & Titman 1993; Gray & Vogel 2016).
2. **Institutional career risk and delegated-mandate constraints.** Active managers face benchmark tracking-error limits and redemption risk during momentum crashes (such as sharp loser rebounds in 2000–2003 and 2009), preventing arbitrageurs from eliminating the premium (Gray & Vogel 2016).
3. **Long-only top decile on liquid mega-caps.** Skipping the short leg avoids short-borrow fees, UK short-sale tax gaps, and the severest short-squeeze crashes (which concentrate in the short loser leg during market rebounds), while trading mega-cap S&P 100 stocks keeps IBKR execution costs low.

Two known counter-forces make this a demanding test: (1) cross-sectional momentum is historically stronger in smaller stocks than in mega-cap S&P 100 names, and (2) post-publication decay (McLean & Pontiff 2016) and the 2000s momentum crashes may reduce or erase the premium over the modern point-in-time S&P 100 sample.

## The sources

- Jegadeesh, N., & Titman, S. (1993). Returns to buying winners and selling losers: Implications for stock market efficiency. *Journal of Finance*, 48(1), 65–91. Only its citation and summary findings (via `value-momentum-everywhere.md` and `quantitative-momentum.md`) were read here; a literature issue will be opened for a full review.
- Gray, W. R., & Vogel, J. R. (2016). *Quantitative Momentum: A Practitioner's Guide to Building a Momentum-Based Stock Selection System*. Wiley Finance. Reviewed in full in `docs/literature/quantitative-momentum.md` (which explicitly proposes testing generic 12-1 top-decile momentum as the first single-stock momentum baseline).
- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985. Reviewed in full in `docs/literature/value-momentum-everywhere.md`.
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in full in `docs/literature/post-publication-decay.md`.
- Parameters (`lookback: 231` trading days ≈ 11 months, `skip: 21` trading days ≈ 1 month, `top_n: 10` for the top decile of 100 stocks, `zero: 0`) are textbook un-tuned defaults fixed before testing.

## The exact rule

- Tickers: the 140 current and surviving former S&P 100 members registered in `registry/tickers/` (`AAPL` through `XRX`, identical to `graham-defensive`, `insider-net-buyers`, and `pead-sp100-sue`), priced on Yahoo Finance and regulated US equity exchanges (NYSE / Nasdaq).
- Point-in-time index filter: `index-history` (`sp100` membership as known at each rebalance date).
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `lookback: 231`, `skip: 21`, `top_n: 10`, `zero: 0`.
- Signal (`score`): `return(lag(price, skip), lookback)` (the 11-month return from 12 months ago to 1 month ago).
- Condition (`when`): `member(sp100) > $zero`.
- Sizing: `weights: equal`, `side: long`, `top: top_n` (equal 10% shares in the top 10 point-in-time S&P 100 winners; three-month Treasury bills before index history starts).
- Benchmark: the default, `1/N` buy-and-hold of the 140-stock universe.

## The result expected, and what refutes it

Expected: over the active point-in-time S&P 100 sample, the top-10 12-1 momentum portfolio should earn higher annualised return and a higher net Sharpe ratio than `1/N` buy-and-hold, pass `DSR` (0.95), `StepM` (10% FWER), regulated venues, and UK tax, and keep trading costs below Carver's one-third limit.

Refuted if mean excess return over `1/N` buy-and-hold after costs and tax is at or below zero, if net Sharpe trails `1/N` over the active S&P 100 period, if `DSR` fails 0.95, if monthly top-10 turnover pushes costs above Carver's one-third limit, or if top-decile S&P 100 momentum stocks fail to outperform the equal-weighted S&P 100 universe even before costs and tax (indicating that mega-cap momentum has decayed or disappeared).
