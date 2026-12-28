# UK property ETF while UK two-year mortgage rates fall

Draw `draw-1228015147`: an explore draw for a quarterly strategy in the real estate market. The draw suggested `IUKP.L`, `XLRE`, `REET`, `SGRO.L`, and `SCHH` as tickers and `bank-of-england-rates` as a signal dataset. This unit is not a revision of another unit, and it has no `family`. We commit this thesis before any test.

## Claim

A quarterly rule on `IUKP.L` (iShares UK Property UCITS ETF) holds the ETF when UK two-year fixed mortgage rates (`IUMBV34`) are flat or falling year over year. Otherwise it holds three-month Treasury bills. We claim this rule beats buying and holding `IUKP.L` on net Sharpe ratio and maximum drawdown.

## Mechanism

UK residential and commercial property values depend directly on domestic borrowing costs and bank credit supply. Unlike US households, who rely on thirty-year fixed loans, UK borrowers rely on short-term fixed mortgages. The Bank of England series `IUMBV34` tracks two-year fixed mortgages at 75% loan-to-value. When two-year mortgage rates rise year over year, refinancing costs jump across UK borrowers. Bank credit tightens, housing turnover slows, and commercial capitalization rates rise. Listed UK property firms and REITs in `IUKP.L` then face falling net asset values and dearer debt. When two-year mortgage rates stay flat or fall, financing eases and property valuations recover.

UK mortgage rates move slowly with monetary policy and bank funding spreads. A quarterly check matches that slow transmission into property cash flows and avoids trading short-term stock noise. Buy-and-hold investors stay invested through tightening cycles and absorb large rate-driven drawdowns. Stepping into three-month Treasury bills earns risk-free carry during tightening regimes.

One counter-mechanism can break the rule. Mortgage rates can rise during healthy economic expansions when strong rent growth offsets higher discount rates. Pierzak (2025) documents that pattern for US equity REITs and ten-year Treasury yields. Sitting in bills during an expansionary rate rise would give up positive property returns.

## Sources

- **Main source:** Charles Goodhart and Boris Hofmann (2008), "House prices, money, credit, and the macroeconomy", *Oxford Review of Economic Policy*, Vol. 24, No. 1 (Spring 2008), pp. 180–205 (also ECB Working Paper No. 888, April 2008). Their quarterly sample runs from 1970 Q1 to 2006 Q4 (`sample_end: 2006-12-31`, `published: 2008-04-01`) across 17 industrialized countries including the UK. They find that tighter monetary and credit conditions depress property returns over multi-quarter horizons.
- **Supporting sources in this repo:**
  - Martin Hoesli and Elias Oikarinen (2012) ([`reits-real-estate-or-stocks.md`](../../docs/literature/reits-real-estate-or-stocks.md)) study the US, UK, and Australia. They show that listed property equities track direct real estate over multi-quarter horizons, not only short-term stock noise.
  - Gunjan Banati, Leonie van Hofwegen, Sarah Wander, and Snjezana Tremblay (2015) ([`reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md)) study REIT rate exposure. They report positive four-factor nominal bond betas across equity REITs (+0.32 overall and +0.71 for industrial REITs).
  - Edward F. Pierzak (2025) ([`reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md)) gives the counter-evidence. US equity REITs posted positive four-quarter returns in 78% of both rising and falling ten-year Treasury yield periods, while recessions drove the worst losses.
- **Related units:** `vnq-real-yield` (daily US REIT timing on ten-year real yields, rejected) and `passive-land-securities` (passive buy-and-hold of UK REIT `LAND.L`). No existing strategy in the registry trades `IUKP.L` or reads `bank-of-england-rates`.

## Dependency graph

`registry/graphs/all.json` records 0 edges with `IUKP.L` as either source or target, and `docs/tickers/IUKP.L.md` does not exist yet. This thesis uses no dependency-graph edges.

## Rule

- **Horizon:** `quarterly`.
- **Universe:** `IUKP.L` (iShares UK Property UCITS ETF, London Stock Exchange, priced in GBX and converted to USD by the harness, dividends reinvested).
- **Benchmark:** `IUKP.L` bought and held over the same dates.
- **Signal:** Monthly Bank of England quoted UK two-year fixed 75% loan-to-value household mortgage rate (`bank-of-england-rates.IUMBV34`), read point-in-time by its `known` date.
- **Condition:** At each quarterly rebalance, hold 100% `IUKP.L` when the latest known `IUMBV34` value is less than or equal to its value `year` (12) monthly observations earlier:
  `series(bank-of-england-rates.IUMBV34) <= lag(series(bank-of-england-rates.IUMBV34), year)`.
  Otherwise hold three-month Treasury bills. Long only, with no leverage and no shorting.
- **Parameters:** `year: 12`.

## Expected and refuting results

- **Expected:** Net Sharpe ratio after costs and UK tax beats buy-and-hold `IUKP.L`. Maximum drawdown shrinks relative to `IUKP.L`, especially during the 2007–2009 global financial crisis and the 2022–2023 UK rate-hiking cycle. Quarterly trading costs stay well below one-third of pre-cost Sharpe. Deflated Sharpe ratio reaches 0.95 or higher, StepM rejects zero alpha, and excess performance stays positive after Goodhart and Hofmann's 2008 publication date.
- **Refuted if:** Net Sharpe ratio fails to beat buy-and-hold `IUKP.L` after costs and UK tax, or maximum drawdown does not improve. The thesis also fails if excess return after costs and tax is at or below zero. It also fails if DSR falls below 0.95 or StepM fails to reject zero alpha. Strong `IUKP.L` returns during rising-mortgage-rate quarters would also refute the mechanism.
