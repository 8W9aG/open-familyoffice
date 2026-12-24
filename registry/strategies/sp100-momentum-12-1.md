# S&P 100 cross-sectional 12-1 momentum

Draw `draw-1202054007`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** S&P 100 stocks that won over the past year, skipping the last month, keep winning, so they beat the whole universe.
- **Rule:** At the start of each month, hold in equal shares the ten S&P 100 members with the highest return from 12 months ago to 1 month ago.
- **Result:** Sharpe +0.60 against buy-and-hold's +0.85 from 2009 to 2026, with a drawdown of 45% against 34%; candidate.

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

## The result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 25.8% of the starting capital, against 148.5% before. The Sharpe ratio is +0.60, against +0.53, and the return a year is 13.7%, against 11.9%. Buy-and-hold has a Sharpe ratio of +0.85. The DSR is 0.994 over 1 trial, against 0.987. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `scripts/backtest.py sp100-momentum-12-1`, on Yahoo Finance daily bars and Wikipedia `sp100` point-in-time index history across the 140 S&P 100 current and surviving former members from 1962-01-03 to 2026-12-01 (16,337 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR costs. The returns are before UK tax.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), position (27.57% mean gross exposure / 27.58% time in market), regulated venues, and UK tax passed. **Excess after costs and tax** (−0.000211 a period vs `1/N`), **competitor** (−0.000047 a period vs `SPY`), and **trading speed** (costs took **80%** of gross Sharpe, well above Carver's one-third limit) failed.

| Metric | Strategy, net (full 1962–2026) | 1/N buy and hold (full 1962–2026) | Strategy, net (active 2009–2026) | 1/N buy and hold (active 2009–2026) |
| --- | --- | --- | --- | --- |
| Total | +12,264.8% | +177,634.1% | +774.8% | +742.5% |
| A year | +7.7% | +12.2% | +12.9% | +12.6% |
| Volatility | 12.5% | 17.0% | 23.8% | 15.9% |
| Sharpe ratio | +0.66 | +0.76 | +0.63 | +0.83 |
| Max drawdown | −45.0% | −55.7% | −45.0% | −42.4% |

Capital efficiency was +13.5%/yr, mean gross exposure was 27.6%, and total costs summed to 2,130.3% of 1962 starting capital (taking 80% of gross Sharpe). Just as in `pead-sp100-sue`, Wikipedia's `index-history/sp100` starts on `2009-01-05`, leaving the first **47.0 years** (`1962-01-03` to `2009-01-02`, 11,832 trading days = 72.4% of the sample) 100% in three-month Treasury bills (+1,313.5% / +5.80%/yr, 0.3% vol, Sharpe +19.06 vs `1/N` +12.06%/yr). That 47-year T-bill era drove both the full-sample `excess after costs and tax` deficit (−0.000211/period) and the full-sample `DSR 1.000` / `StepM` pass.

During the **17.9-year active S&P 100 era** (`2009-01-05` to `2026-12-01`, 4,505 trading days), the top-10 momentum book actually **beat `1/N` buy-and-hold on net total return and CAGR after IBKR costs and before UK tax** (+774.8% / **+12.88%/yr** vs +742.5% / **+12.64%/yr**, arithmetic spread **+1.77%/yr**, `t = +0.36`), including strong outperformance in 2020 (+22.5% vs `1/N`), 2023 (+29.2%), and 2024 (+15.5%). However, concentrating into 10 high-beta winners raised volatility by half (**23.8%** vs **15.9%**), so active-era net Sharpe (**+0.63**) still trailed `1/N` (**+0.83**).

**The signal before costs (215 monthly rebalances, 2009–2026).** Computing gross monthly returns directly on point-in-time S&P 100 members confirms a positive but noisy mega-cap momentum return spread whose risk-adjusted edge is absorbed by concentration volatility and monthly turnover:

| Portfolio (gross, point-in-time S&P 100, 215 months) | Mean/month | CAGR | Volatility | Gross Sharpe |
| --- | --- | --- | --- | --- |
| Top 10 winners (`D10`) | +1.37% | +15.19%/yr | 21.6% | +0.76 |
| All S&P 100 members (equal-weight) | +1.09% | +12.31%/yr | 17.0% | +0.77 |
| Bottom 10 losers (`D1`) | +1.23% | +10.45%/yr | 31.6% | +0.47 |

- **Top 10 minus equal-weight S&P 100:** **+0.28%/month** (**+3.37%/yr**), paired `t = +0.87`.
- **Top 10 minus bottom 10 (`WML`):** **+0.15%/month** (**+1.77%/yr**), paired `t = +0.24` (with `D10` beating `D1` by +4.74%/yr in geometric CAGR because `D1`'s 31.6% volatility suffered heavy variance drag).
- **Monthly replacement rate:** an average of **2.8 stocks/month (28.1% one-way monthly turnover)** changed in the top 10, which combined with IBKR costs and annual UK capital gains realisations to take 80% of gross Sharpe.

**The thesis partially held on raw return but failed its risk-adjusted and cost criteria.** Top-10 12-1 momentum generated +3.37%/yr gross return spread and modestly beat `1/N` net of costs and before UK tax over 2009–2026 (+12.88% vs +12.64%/yr), but it triggered our refutation conditions: full-sample excess return was negative (−0.000211/period), active-era net Sharpe trailed `1/N` (+0.63 vs +0.83) due to 23.8% concentrated volatility, and monthly turnover pushed costs to 80% of gross Sharpe.

**Update after #1353:** Trimming pre-index years starts the backtest on 2009-01-02 (4,582 periods, 100% time in market). The verdict changes from `candidate` to **`rejected`** (net CAGR +5.1%/yr, net Sharpe +0.36 vs buy-and-hold +1.58 and 1/N +1.71, DSR 0.933 against 0.95).

## What it did without

- **Quarterly rebalancing and broader/volatility-scaled holdings.** Gray and Vogel (2016) rebalance quarterly (cutting turnover roughly 3×) and hold ~40–50 stocks; a future revision using quarterly rebalancing and a wider top-20 basket with `inverse_volatility` weights would directly target both the 80% cost share and the 23.8% volatility penalty.
- **Pre-2009 point-in-time index membership and delisted stocks.** Wikipedia's `sp100` history begins in 2009, leaving 47 years of the Yahoo price sample dormant in bills, and the 140-stock universe still excludes delisted former S&P 100 companies (survivorship warning).
- **Full review of Jegadeesh and Titman (1993).** Opened as #1228.

## Literature issues opened

- #1228: Jegadeesh & Titman (1993), *Journal of Finance* 48(1), 65–91 (Gray & Vogel 2016, Asness, Moskowitz & Pedersen 2013, and McLean & Pontiff 2016 are already reviewed in full in `docs/literature/`).
