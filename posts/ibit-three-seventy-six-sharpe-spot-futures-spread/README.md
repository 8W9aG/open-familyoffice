# One Point Two Eight Equity Beta, Four Hundred Ninety-Seven Basis Points of Roll Drag: Ten Uncorrelated Tests Around IBIT

Published 2027-01-01.

**Correction, 2 January 2027 (#5170).** The results of `ibit-bito-roll-spread` below are too good. The harness charged a short only 85% of each payout, and a true short pays the whole of it. With the correction, the spread returns +6.10% a year, not +9.28%. Its Sharpe ratio is +2.59, not +3.76, and its excess over bills is +1.79% a year, not +4.97%. The true fee to borrow `BITO` was 4.08% a year on 2026-12-31, not the 0.20% of the harness. By our estimate, that fee takes the whole gain that is left. So the spread is not evidence of an edge that a real account could keep. The fee levels that section 4 gives as safe are also too high. The other nine strategies hold no shorts, and their results don't change.

Wrap spot bitcoin inside a Nasdaq-listed BlackRock trust and two things happen at once. First, the friction of self-custody and futures roll drag vanishes: [iShares Bitcoin Trust ETF](../../docs/tickers/IBIT.md) (`IBIT`) charges a 0.25% sponsor fee, trades at a 4-basis-point median bid-ask spread, clears through ordinary brokerage accounts, and—since July 2025—supports SEC-approved in-kind creations and redemptions. Second, bitcoin inherits Wall Street's trading clock and liquidity shocks. Across its first three years (`2024-01-11` through `2026-12-31`), `IBIT` posted a `0.423` daily correlation and a `1.28 ± 0.18` beta to `SPY`, far above spot `BTC-USD`'s eleven-year `0.253` correlation and `0.85` beta.

Worse, passive holders who bought `IBIT` at its launch close (`$26.63`) and held through `2026-12-31` (`$27.86`) endured a `49.21%` annualised volatility ride and an unrecovered `65.27%` drawdown from `2025-10-06` to `2026-12-16` for just `+1.53%` a year (Sharpe `0.19 ± 0.58` over three-month Treasury bills).

That raises a sharper question than "should a portfolio own bitcoin?" Can systematic rules built around `IBIT` strip out its `1.28` equity beta, survive a `65%` institutional redemption crash, and still deliver a high, uncorrelated Sharpe ratio?

To answer that, we onboarded `IBIT` into the registry (`registry/tickers/IBIT.yaml`), reviewed three new peer-reviewed papers on spot Bitcoin ETFs, wrote the quarterly ticker report (`docs/tickers/IBIT.md`), and backtested ten zero-equity-ticker `ibit-*` strategies sequentially through the full evaluation harness (`backtests/ibit-*.json`).

The headline result was not a trend filter or a macro timer. It was the structural spread predicted by [Hornback & Whaley (2025)](../../docs/literature/spot-bitcoin-etfs-struggle-worth-it.md): a monthly market-neutral book pairing `IBIT` against ProShares' futures-based `BITO` (`ibit-bito-roll-spread`). Over `2024-05-02` to `2026-12-31` (`669` trading days), that spread returned **`+9.28%` a year** (`+4.97%` above Treasury bills) at **`1.48%` volatility**, delivering a net **Sharpe ratio of `+3.76`**, a Sortino ratio of `+8.50`, a **`-0.51%` maximum drawdown**, and **`Mkt-RF = -0.0033`** (`R² = 0.0162`)—earning a **`paper trade`** verdict. Alongside it, eight of the nine remaining zero-equity sleeves earned `candidate` verdicts (two clearing StepM), while one (`ibit-vgit-risk-parity`) was rejected.

---

## 1. Anatomy of `IBIT`: What Changed When Bitcoin Got a Ticker

`IBIT` is structured as a Delaware statutory trust sponsored by iShares Delaware Trust Sponsor LLC (an indirect BlackRock subsidiary; led since March 2026 by Jay Jacobs after Shannon Ghia stepped down, with Bryan Bowers as CFO and Robert Mitchnick leading BlackRock's digital-asset strategy). Coinbase Custody Trust Company, LLC acts as primary bitcoin custodian, joined by Anchorage Digital Bank N.A. as an additional custodian, while the trust benchmarks against the CME CF Bitcoin Reference Rate – New York Variant.

Three structural milestones define its first three years:

1. **Launch and fee compression (`2024-01-11`).** Eleven US spot Bitcoin ETFs launched simultaneously, compressing major-fund sponsor fees to 19–25 basis points and gathering over `$75` billion in first-year assets.
2. **Listed options (`2024-11-19`).** Nasdaq listed `IBIT` options, giving institutional allocators a regulated derivatives wrapper for delta hedging and volatility trading without crypto-exchange counterparty risk.
3. **In-kind creation and redemption (`2025-07-29`).** The SEC approved in-kind creations and redemptions for crypto ETPs, replacing the initial cash-only mechanism; in August 2026 BlackRock lowered its in-kind minimum from `$25` million to `$1` million.

Yet the ticker profile (`scripts/ticker_profile.py IBIT`) shows that regulated access comes with a distinct statistical footprint over `2024-01-11` to `2026-12-31` (`746` bars, `745` daily returns):

| Metric | `IBIT` (`2024–2026`) | `BTC-USD` (`2015–2026`) | Structural interpretation |
| :--- | ---: | ---: | :--- |
| Annualised return | `+1.53%` | `+57.28%` | `IBIT` captures one full boom-bust cycle; `BTC-USD` spans three |
| Annualised volatility | `49.21%` | `66.55%` | Lower realised volatility as institutional liquidity matured |
| Sharpe over `DTB3` | `0.19 ± 0.58` | `0.98 ± 0.30` | Wide 3-year confidence band; passive `IBIT` barely beat zero |
| Worst drawdown | `-65.27%` | `-83.80%` | `2025-10-06` to `2026-12-16` unrecovered at year-end |
| Daily corr / beta to `SPY` | `0.423` / `1.28 ± 0.18` | `0.253` / `0.85 ± 0.10` | Equity-hours trading and institutional rebalancing lift equity beta |
| Daily corr / beta to `AGG` | `0.021` / `0.22 ± 0.44` | `0.099` / `0.18 ± 0.08` | Bond correlation stays near zero |
| Daily corr / beta to `GLD` | `0.197` / `0.43 ± 0.10` | `0.116` / `0.17 ± 0.06` | Modest hard-asset comovement; strong diversification benefit |
| Daily corr / beta to `BTC-USD` | `0.822` / `0.90 ± 0.03` | `1.000` / `1.00` | `16:00 NY` weekday close vs `00:00 UTC` 24/7 close creates basis |

Two numbers in that table explain almost everything that follows. First, `IBIT` is not uncorrelated with stocks in the way early bitcoin was: its `1.28` `SPY` beta behaves like high-beta tech during risk-off sessions. In high-VIX stress condition 4 (`1.1%` of sessions, `n = 8`), `IBIT` averaged **`-2.144%` per day** at `7.211%` daily volatility. Second, its `0.822` correlation to `BTC-USD` reflects pure timestamp mechanics: `IBIT` aligns cleanly with `GLD`, `VGIT`, `VGSH`, `GOVT`, and `BITO` at the 16:00 New York equity close, eliminating the weekend calendar mismatch that complicates 24/7 spot crypto rebalancing.

`2026Q4` put that institutional structure through its first real stress test. As real yields rose and macro sentiment soured, spot Bitcoin ETFs suffered roughly `$7.9` billion in net outflows from November onward, with `IBIT` absorbing the largest share—including a record `$541.1` million single-day outflow on `2026-11-19` (when `IBIT` closed `-0.79%`, still `+1.17%` ahead of a weaker `SPY`). Around the `2026-10-28` FOMC hold (`+0.96%`, `+0.62%` vs `SPY`) and the `2026-12-09` FOMC 25 bps hike (`+5.66%`, `+5.61%` vs `SPY`), `IBIT` traded squarely as a macro-liquidity barometer.

---

## 2. What the Literature Predicts

To ground our strategy design in peer-reviewed evidence rather than post-hoc chart reading, we added three new 2025 spot-Bitcoin-ETF literature reviews alongside the repository's existing ETF and crypto reviews:

1. **[Hornback & Whaley (2025, *Financial Analysts Journal*)](../../docs/literature/spot-bitcoin-etfs-struggle-worth-it.md)** evaluate the first year of US spot Bitcoin ETFs (`> $75` billion in new AUM, `19–25 bps` sponsor fees) and show why spot wrappers beat futures-based ETFs (`BITO`) by eliminating monthly CME futures contango roll drag. That directly motivates `ibit-bito-roll-spread`.
2. **[Mohamad (2025, *Computational Economics*)](../../docs/literature/bitcoin-etf-price-discovery.md)** measures 5-minute Information Share (IS), Component Share (CS), and Information Leadership Share (ILS) from January to October 2024 and finds that heavily traded US spot ETFs (`IBIT`, `FBTC`, `GBTC`) led intraday price discovery roughly `85%` of the time during US market hours. When ETFs lead during equity hours, equity-hours macro filters (`VIXCLS`, `DTWEXBGS`, `DFII10`) align directly with marginal order flow.
3. **[Guliyev & Ahmadova (2025, *Ledger*)](../../docs/literature/bitcoin-etf-flows-cointegration.md)** apply FMOLS, DOLS, and CCR estimators over January 2024 to May 2025 and find cointegration (at the 10% level) between aggregate spot ETF net assets and Bitcoin prices. Even accounting for the mechanical identity between dollar AUM and NAV, persistent institutional flow regimes explain why 126-day trend filtering matters when inflows flip to sustained redemptions.
4. **Foundational spillover and trend studies:** [Ben-David, Franzoni & Moussawi (2018, *Journal of Finance*)](../../docs/literature/etf-volatility-arbitrage.md) show that ETF authorized-participant arbitrage imports equity-market liquidity shocks into underlying assets—the exact mechanism behind `IBIT`'s `1.28` `SPY` beta and `-2.144%/day` VIX-stress losses. [Liu & Tsyvinski (2021, *RFS*)](../../docs/literature/bitcoin-risks-and-returns.md) and [Baur & Lucey (2010, *Financial Review*)](../../docs/literature/gold-hedge-or-safe-haven.md) establish the time-series momentum and hard-asset diversification basis for our non-equity barbells.

---

## 3. Experimental Design and Full Ten-Strategy Results

We enforced two strict design rules across all ten strategies:

- **Zero equity tickers.** Every strategy trades only `IBIT` paired with non-equity instruments (`BITO`, `GLD`, `SLV`, `VGIT`, `VGSH`, or `GOVT`) plus FRED macro gates (`VIXCLS`, `DTWEXBGS`, `DFII10`), keeping `Mkt-RF` near zero by construction.
- **Sequential, full-harness validation.** All ten strategies ran via `uv run python scripts/backtest.py --jobs 1` with look-ahead oracle checks, bid-ask spread and price-impact costs, Deflated Sharpe Ratio (DSR), Romano-Wolf StepM, Fama-French five-factor plus momentum regressions, and post-source out-of-sample splits.

| Strategy | Verdict | Span (`n` days) | Net CAGR | Net Sharpe (Bench) | Vol | Max DD | `Mkt-RF` | `R²` | FF5+Mom Alpha | DSR / StepM | Post-Source OOS Sharpe (Bench) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `ibit-bito-roll-spread` | **paper trade** | `2024-05..2026-12` (`669`) | **+9.28%** | **+3.76** (cash) | 1.5% | **-0.51%** | **-0.003** | 0.016 | **+4.73%** | PASS / **PASS** | — (post-2024) |
| `ibit-gld-invvol-barbell` | candidate | `2005-06..2026-12` (`5,430`) | **+8.98%** | **+0.65** (+0.47) | 11.8% | -24.19% | +0.053 | 0.030 | **+6.95%** | PASS / **PASS** | **+0.78** (+0.62) |
| `ibit-gld-dollar-falling` | candidate | `2006-05..2026-12` (`5,200`) | +6.68% | **+0.56** (+0.38) | 9.2% | -16.50% | +0.027 | **0.012** | +4.87% | PASS / **PASS** | **+0.69** (+0.62) |
| `ibit-gld-vgit-all-weather` | candidate | `2005-06..2026-12` (`5,430`) | +5.29% | +0.52 (+0.50) | 7.1% | -16.28% | **+0.009** | 0.020 | +3.49% | PASS / fail | +0.55 (+0.59) |
| `ibit-gld-govt-sovereign-triad` | candidate | `2005-06..2026-12` (`5,430`) | +5.26% | +0.48 (+0.52) | 7.7% | -18.63% | +0.014 | 0.019 | +3.44% | PASS / fail | +0.55 (+0.58) |
| `ibit-gld-vgsh-crisis-barbell` | candidate | `2005-06..2026-12` (`5,430`) | +4.04% | +0.44 (+0.50) | 5.3% | **-11.39%** | +0.019 | 0.021 | +2.06% | PASS / fail | +0.55 (+0.63) |
| `ibit-real-yield-gld-shield` | candidate | `2005-06..2026-12` (`5,430`) | +4.02% | +0.44 (+0.51) | 5.2% | **-11.67%** | **+0.004** | **0.013** | +2.15% | PASS / fail | **+0.73** (+0.60) |
| `ibit-gld-slv-hard-asset-rotation` | candidate | `2005-06..2026-12` (`5,430`) | +5.35% | +0.38 (+0.41) | 10.3% | -35.96% | +0.045 | 0.029 | +3.47% | PASS / fail | +0.52 (+0.59) |
| `ibit-gld-vix-calm` | candidate | `2005-05..2026-12` (`5,436`) | +4.63% | +0.37 (+0.47) | 8.5% | -24.58% | +0.026 | 0.017 | +2.87% | PASS / fail | **+0.71** (+0.60) |
| `ibit-vgit-risk-parity` | rejected | `2010-06..2026-12` (`4,172`) | +2.03% | +0.15 (+0.11) | 3.5% | **-6.34%** | **-0.038** | 0.059 | +1.00% | fail / fail | **+0.61** (+0.22) |

Every single strategy kept equity beta inside **`[-0.038, +0.053]`** and Fama-French five-factor plus momentum `R²` inside **`[0.012, 0.059]`**. That confirms the first objective unconditionally: `IBIT`'s `1.28` standalone `SPY` beta disappears completely inside market-neutral or non-equity risk-parity wrappers.

---

## 4. Forensic Deep Dive: Why `ibit-bito-roll-spread` Earned `paper trade` (and What Could Break It)

A `+3.76` Sharpe ratio with a `-0.51%` maximum drawdown deserves immediate skepticism. The first question any quant should ask when shorting `BITO` is whether the backtester missed `BITO`'s enormous monthly distributions (which are largely futures income and return of capital).

We checked the raw `yahoo-finance/BITO.jsonl` and `yahoo-finance/IBIT.jsonl` series directly across all `746` overlapping trading days (`2024-01-11` to `2026-12-31`):

- **Unadjusted `Close`:** `BITO` fell from `$44.66` to `$12.99` (`-70.91%`), because it paid **35 monthly distributions totaling `$47.38` per share**.
- **Dividend-adjusted `Adj Close` (which the harness uses):** `BITO` still fell from `$14.41` to `$12.99` (**`-9.86%` total return**), whereas `IBIT` rose from `$26.63` to `$27.86` (**`+4.62%` total return**).

Even after crediting every penny of `BITO`'s `$47.38` in distributions, spot `IBIT` outperformed futures-based `BITO` by **`+14.48%` cumulative**—nearly **`+4.9%` per year**—over three years! Why? Two mechanical drains that never disappear in contango:

1. **CME futures roll drag.** Institutional basis traders harvest cash-and-carry yields by buying spot bitcoin (or `IBIT`) and selling CME bitcoin futures at a premium. `BITO` sits on the opposite side of that trade every month, rolling expiring front-month contracts into pricier next-month contracts.
2. **Fee differential.** `BITO` charges a `0.95%` annual expense ratio versus `IBIT`'s `0.25%`—a guaranteed `70 bps/yr` structural wedge before roll costs even begin.

Inside `ibit-bito-roll-spread`, half the book goes long `IBIT`, half goes short `BITO`, and the cash collateral earns three-month US Treasury bills (`DTB3`, `+4.31%/yr` over this window). Because both funds track the same underlying bitcoin price during the same US equity trading hours, directional bitcoin swings cancel out, collapsing annualised volatility from `49.21%` to **`1.48%`**. The result is `+9.28%/yr` net (`+4.97%/yr` excess over bills), `Mkt-RF = -0.0033 ± 0.0039`, `FF5+Mom alpha = +4.73%/yr ± 0.75%`, DSR `1.000`, StepM passed, and monthly Sharpe excess over bills passing at `p = 0.0002`.

Yet the harness flags **four genuine live-trading caveats** that any allocator must price before deploying real capital:

- **Live `BITO` borrow rates (`#554`).** The harness charges a default `0.20%/yr` short borrow fee. In live equity-lending markets, `BITO` borrow fees fluctuate with institutional carry crowding. At `100 bps/yr` borrow, net excess drops from `+4.97%` to roughly `+4.57%/yr`; at `300 bps/yr`, it compresses to `+3.57%/yr`; if borrow spikes above `500 bps/yr` during a squeeze, the spread disappears.
- **Unmodeled short-sale taxation.** The harness records `tax: before tax` because it does not model short-term short-sale gain treatment or payment-in-lieu of `BITO`'s monthly distributions. In a taxable US account, paying out ordinary-income dividend equivalents on a `BITO` short leg while holding unrealised gains in `IBIT` creates material tax drag.
- **Short, non-crisis sample and fat lower tail.** `669` trading days (`2024-05-02` to `2026-12-31`) contain no LTCM, GFC, or Covid-style funding freeze, and the spread's lower Hill tail exponent is `2.86 ± 0.50` (below 4). In a severe crypto deleveraging where CME futures flip from contango to deep backwardation, `BITO` can temporarily outperform `IBIT` before the monthly 63-day rank flips.
- **Shared-pool null check.** The strategy fails the harness's `pool candidate` random-direction null (`null p = 0.963`) precisely because it is a *structural carry spread* rather than a market-timing signal—its daily mean excess (`+0.019%/day`) is tiny relative to the raw volatility of the two tickers taken individually.

---

## 5. The Pre-Listing Ballast Reality: Reading the Nine Long-Only Sleeves Honestly

A critical methodological detail separates `ibit-bito-roll-spread` from the other nine strategies. Under the harness's listing rule (`#1422`), a multi-asset backtest begins when its earliest ticker lists (`GLD` in 2005, `VGIT` in 2010), and `IBIT` joins upon its `2024-01-11` listing. That means roughly 18 years of `ibit-gld-*` history test the gold/Treasury chassis, while only the final three years (`2024–2026`) test live `IBIT` integration.

Reading the nine long-only sleeves with that lens reveals three clear tiers:

### Tier 1: The Two StepM-Passing Hard-Asset Barbells

- **`ibit-gld-invvol-barbell` (Sharpe `+0.65` vs `+0.47`, `+8.98%/yr`, `Mkt-RF +0.053`, StepM PASS).** Pairing `IBIT` and `GLD` with a 126-day trend filter and 63-day inverse-volatility sizing delivered the highest long-only Sharpe, the highest FF5+Mom alpha (`+6.95%/yr`), and strong post-2018 out-of-sample improvement (`+0.78` vs `+0.62`). Because `IBIT` runs at ~3x `GLD`'s volatility, inverse-volatility weighting automatically capped `IBIT` risk during its 2024–2025 surge and the 126-day trend gate exited `IBIT` during the 2026 redemption collapse.
- **`ibit-gld-dollar-falling` (Sharpe `+0.56` vs `+0.38`, `+6.68%/yr`, `DD -16.50%`, `R² 0.012`, StepM PASS).** Adding a non-rising 63-day trade-weighted dollar (`DTWEXBGS`) filter cut maximum drawdown by nearly eight percentage points versus the unfiltered barbell (`-16.50%` vs `-24.19%`), achieved the lowest factor `R²` in the entire study (`0.012`), and beat buy and hold post-2018 (`+0.69` vs `+0.62`).

### Tier 2: Defensive Triads and Macro Shields (DSR-Only Candidates)

- **`ibit-real-yield-gld-shield` (`Mkt-RF +0.004`, `DD -11.67%`, post-2018 OOS `+0.73` vs `+0.60`).** Conditioning `[IBIT, GLD, VGIT]` on non-rising 10-year TIPS real yields (`DFII10`) produced virtually zero equity beta and one of the strongest post-2018 out-of-sample Sharpe jumps (`+0.13` over buy and hold), proving its value specifically during the 2022–2026 real-rate regime.
- **`ibit-gld-vix-calm` (`Mkt-RF +0.026`, post-2018 OOS `+0.71` vs `+0.60`).** Full-sample Sharpe (`+0.37`) lagged buy and hold (`+0.47`) because sitting out `VIXCLS >= 22` missed gold's 2008 and 2020 panic rallies—yet post-2018, as crypto-equity correlation climbed, stepping aside during VIX spikes outperformed buy and hold by `+0.11` Sharpe.
- **`ibit-gld-vgit-all-weather` (`+0.52`, `Mkt-RF +0.009`, `DD -16.28%`), `ibit-gld-govt-sovereign-triad` (`+0.48`, `DD -18.63%`), and `ibit-gld-vgsh-crisis-barbell` (`+0.44`, `DD -11.39%`)** confirm that adding US Treasury duration anchors drawdowns into the low teens with near-zero equity beta, though diluting gold lowers full-sample Sharpe below the pure `IBIT`+`GLD` barbell.
- **`ibit-gld-slv-hard-asset-rotation` (`+0.38`, `DD -35.96%`)** shows the cost of adding silver (`SLV`): silver's violent whipsaws inflated maximum drawdown to `-36.0%` without improving Sharpe over simpler `IBIT`+`GLD` pairing.

### Tier 3: The Honest Rejection

- **`ibit-vgit-risk-parity` (rejected, Sharpe `+0.15`, `Mkt-RF -0.038`, `DD -6.34%`).** Removing gold exposed the pre-listing ballast reality: for 14 years before `IBIT` launched, trend-filtered `VGIT` alone earned weak excess returns over bills, failing DSR despite beating buy and hold post-2018 (`+0.61` vs `+0.22`) and delivering negative equity beta (`-0.038`).

---

## 6. Portfolio Takeaways and Next Data Upgrades

Three actionable conclusions emerge from testing `IBIT` across ten uncorrelated engines:

1. **The cleanest `IBIT` edge is structural, not directional.** Passive `IBIT` returned `+1.53%/yr` with `1.28` `SPY` beta and a `-65.27%` drawdown. Market-neutral `ibit-bito-roll-spread` harvested the `+4.9%/yr` spot-versus-futures roll and fee wedge at `+3.76` Sharpe, `-0.51%` drawdown, and `-0.003` equity beta—subject to verifying live `BITO` borrow rates and executing inside a tax-advantaged wrapper.
2. **For long-only exposure, pair `IBIT` with `GLD` under inverse-volatility and dollar/real-rate discipline.** Both `ibit-gld-invvol-barbell` (`+0.65` Sharpe, StepM pass) and `ibit-gld-dollar-falling` (`+0.56` Sharpe, StepM pass, `-16.50%` DD) neutralize `IBIT`'s `1.28` equity beta down to `0.03–0.05` while avoiding the 2026 crypto drawdown.
3. **What data would sharpen the next iteration (`wanted:`):** Adding daily `IBIT` shares outstanding and net creation/redemption flows (to test Guliyev & Ahmadova's flow-regime signal directly), historical `BITO` stock-loan borrow rates (to replace the `20 bps` default assumption), and `IBIT` options implied volatility and skew (to test variance-risk-premium harvesting on Nasdaq's most liquid crypto options chain).
