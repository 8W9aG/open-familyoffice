# The 1989 Phantom Double and the Transatlantic Oil Trade: Inside 42 Years of Shell (SHEL)

Shell plc (`SHEL`) is the most famous textbook anomaly in international finance, a $10.8-billion-a-quarter cash machine in 2026, and a quiet trap for anyone who backtests raw vendor prices without inspecting the tape first. Across 10,781 daily Yahoo Finance bars from March 12, 1984 to December 23, 2026, we audited Shell's data, reviewed four foundational academic papers on twin-share location, carbon-transition pricing, ADR arbitrage, and carbon tail risk, and tested ten pre-registered systematic strategies net of spreads and UK tax. Nine strategies failed, one survived as a `candidate` (`shel-xom-transatlantic-rotation`, DSR 0.993, post-2018 out-of-sample Sharpe +0.550), and a single pre-1994 data defect showed how easily a daily reversal rule can hallucinate a +2.36 Sharpe before bleeding −85.27% in the real world.

## 1. Corporate architecture, 2022 unification, and the 2026 LNG pivot

`SHEL` is the NYSE-listed American Depositary Share representing two ordinary shares of London-domiciled Shell plc, administered by JPMorgan Chase Bank, N.A. For more than a century after the 1907 alliance between Royal Dutch Petroleum and Shell Transport and Trading, Shell carried one of the most baroque share structures in global equities. The 2005 unification merged the two parent companies into Royal Dutch Shell plc but kept dual Class A (Dutch-taxed) and Class B (UK-taxed) lines. In January 2022, the board finally collapsed both lines into a single ordinary share, dropped "Royal Dutch" from the name, and moved full tax residence to the United Kingdom. That single structural change eliminated the 15% Dutch dividend withholding tax that had historically dragged on Class A ADR holders, leaving UK-sourced Shell dividends with 0% UK withholding tax.

Under CEO Wael Sawan (appointed January 1, 2023, after 25 years inside Shell), CFO Sinead Gorman (appointed April 1, 2022), and Chair Sir Andrew Mackenzie (appointed May 18, 2021, former BHP CEO), Shell pivoted hard toward capital discipline, buybacks, and global liquefied natural gas. Two 2026 milestones define the current franchise:

- **ARC Resources acquisition (completed September 2, 2026):** Shell closed a $16.5 billion enterprise-value takeover of Canadian Montney producer ARC Resources, adding roughly 370,000 barrels of oil equivalent per day of gas and liquids to anchor its LNG Canada feedstock.
- **Q3 2026 blowout and LNG Canada Phase 2 FID (October 29, 2026):** Shell reported $10.81 billion in adjusted earnings (nearly double Q3 2025), $21.04 billion in operating cash flow, and $16.32 billion in free cash flow. Chemicals and Products surged to $3.86 billion as global indicative refining margins spiked to $42/bbl. Management took final investment decision on LNG Canada Phase 2, launched another $5 billion quarterly buyback, and maintained its $0.3906 per ordinary share ($0.7812 per ADS) interim dividend.

On `2026-10-29`, `SHEL` rose +2.36% (+2.74% less `SPY`) to $107.67. Six weeks later, on `2026-12-11`, easing Middle East conflict fears and a 2.4-million-barrel US crude inventory build knocked Brent down 6.29% to $84.51/bbl and WTI down 6.14% to $76.88/bbl. `SHEL` dropped −5.44% (−5.69% less `SPY`), its worst session of the quarter, before finishing `2026-12-23` at $97.47 (+3.37% for Q4 2026).

## 2. The forensic catch: Yahoo Finance's 1984–1993 phantom volatility

Before writing a single rule, `scripts/ticker_profile.py SHEL` flashed an unmistakable warning sign: a mega-cap European oil major showed 47.58% annualized volatility, +3.17 skewness, 141.83 kurtosis (normal = 3), Hill tail exponents below 1.8, and a +0.119 lag-21 daily autocorrelation. None of those numbers belongs on a London-listed supermajor.

Auditing the raw bars exposed a severe vendor splice defect in Yahoo Finance's pre-1994 history:

- **The 1989 phantom double:** On `1989-01-18`, `SHEL`'s close jumps from $7.344 to $14.688—an exact **+100.00%** one-day move representing an unadjusted 2-for-1 split in the legacy Royal Dutch / Shell ADR splice.
- **First-business-day monthly collapses:** Between `1984-03-12` and `1993-12-01`, **74 of the 80 sessions** in Shell's entire 42.8-year history with `|return| > 15%` occur before 1994. Dozens fall on the first business day of the month (`1985-04-01`, `1985-07-01`, `1985-08-01`, `1985-10-01`, `1985-11-01`, `1986-09-02`, `1986-10-01`, `1986-12-02`, `1987-06-01`, `1987-07-01`, `1987-09-01`, `1993-11-01`, `1993-12-01`), dropping 15% to 33% and snapping back days later. That exact monthly-reset rhythm created the +0.119 lag-21 autocorrelation.

Separating the corrupted decade from the clean modern tape makes the contrast stark:

| Era | Trading days | CAGR | Annualized vol | Max daily move | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| 1984–1994 | 2,732 | +30.39% | 81.24% | 100.0% | Vendor splice and monthly-reset artifacts |
| 1995–2004 | 2,519 | +11.51% | 26.62% | 9.2% | Clean daily tape; pre-unification bull cycle |
| 2005–2014 | 2,517 | +6.83% | 27.59% | 17.0% | 2005 merger, 2008 GFC, $100 oil plateau |
| 2015–2021 | 1,763 | −0.29% | 32.89% | 19.7% | Shale glut, COVID −67.23% crash, dividend cut |
| 2022–2026 | 1,249 | +21.46% | 24.70% | 8.1% | Unification, LNG supercycle, capital discipline |
| **Clean 1995–2026** | **8,048** | **+8.84%** | **28.13%** | **19.7%** | **Skew −0.06, kurtosis 14.11, lag-21 AC −0.001** |

Once you strip out 1984–1994, `SHEL`'s statistical signature snaps into focus. Annualized volatility drops from 47.58% to 28.13%. Kurtosis drops from 141.83 to 14.11. Lag-21 autocorrelation vanishes from +0.119 to −0.001. Meanwhile, lag-1 daily autocorrelation stays genuinely negative at **−0.043** (−3.9 SE), and only six authentic crisis days exceed 15%—two in October 2008 (`2008-10-13` +17.0%, `2008-10-28` +15.6%) and four in March 2020 (`2020-03-09` −17.2%, `2020-03-16` −15.8%, `2020-03-18` −15.7%, `2020-03-24` +19.7%).

## 3. Dividend gravity and the 2026 equity decoupling

Two structural properties govern how `SHEL` compounds and diversifies a portfolio:

1. **Dividend gravity:** From `1984-03-12` to `2026-12-23`, `SHEL`'s nominal share price rose **32.16-fold** ($3.03 to $97.47), while dividend-adjusted total return rose **266.26-fold** ($0.366 to $97.47). Over **88%** of long-run shareholder wealth came from reinvested dividends. Just as we observed in [ExxonMobil (XOM)](../xom-untimable-supermajor/README.md) and [Petrobras (PBR)](../pbr-presalt-sovereign-risk/README.md), stepping into Treasury bills on a high-payout oil major forfeits an enormous carry engine that a timing signal must work overtime to replace.
2. **Macro correlation regime shift:** Across 1995–2026, `SHEL` co-moved most tightly with integrated oil peers `CVX` (+0.727), `XOM` (+0.723), `COP` (+0.695), and `OXY` (+0.629), followed by `SPY` (+0.574), `USO` (+0.544), `VIXCLS` (−0.413), the broad US dollar `DTWEXBGS` (−0.292), long Treasuries `TLT` (−0.252), `DCOILWTICO` (+0.243), and sterling `DEXUSUK` (+0.201). By 2026, `SHEL`'s daily correlation with `SPY` had collapsed to **−0.070**, while its peer and crude ties held firm (`CVX` +0.697, `XOM` +0.695, `USO` +0.539, `DCOILWTICO` +0.486). Shell behaved like a pure energy and refining asset rather than a generic equity-beta proxy.

## 4. Literature framework

To avoid ad-hoc data mining, we grounded our strategy suite in four newly reviewed academic papers alongside the repository's existing crude-oil and momentum literature:

- **Location of trade and investor clienteles (`docs/literature/location-of-trade-twin-stocks.md`):** Froot and Dabora (1999, *JFE*) proved that Royal Dutch and Shell Transport deviated wildly from their legally fixed 60:40 cash-flow split and co-moved with the indices where they traded most heavily. Even after unification, Shell anchors London's FTSE 100 while remaining excluded from the S&P 500, motivating a UK-clientele relative-momentum test against `EWU`.
- **Global carbon-transition risk (`docs/literature/global-carbon-transition-risk.md`):** Bolton and Kacperczyk (2023, *JF*) analyzed over 14,400 firms across 77 countries and documented a global carbon return premium that widened after the 2015 Paris Agreement, especially under stricter European climate policy. That transatlantic policy wedge motivates rotating monthly between European-domiciled `SHEL` and US-domiciled `XOM`.
- **ADR multi-market arbitrage (`docs/literature/adr-multi-market-arbitrage.md`):** Gagnon and Karolyi (2010, *JFE*) measured 506 cross-listed stocks and found tight average parity (4.9 bps) punctuated by wide deviations when FX volatility and holding costs spike, motivating both a `DEXUSUK` sterling regime filter and a short-horizon ADR pullback test.
- **Carbon tail risk (`docs/literature/carbon-tail-risk.md`):** Ilhan, Sautner, and Vilkov (2021, *RFS*) showed that climate policy uncertainty prices into steep out-of-the-money put skew (`SlopeD`) for carbon-intensive firms, motivating a `VIXCLS` crash-tail filter combined with volatility targeting.

We complemented these four pillars with tests of Shell's LNG franchise (`LNG`), refining crack proxy (`GASREGW` vs. `DCOILWTICO`), physical crude inventories (`wpsr.crude`, Gorton et al. 2013), broad US dollar headwinds (`DTWEXBGS`), and equity-bond dual momentum (`TLT`, Moskowitz et al. 2012).

## 5. Ten pre-registered strategies: full scoreboard

Every strategy was specified before running `scripts/backtest.py`, sized to a 20% annualized volatility target, and evaluated net of spreads, realistic turnover, and UK tax rules through `2026-12-23`.

| Strategy | Verdict | Window | Time in mkt | Net CAGR | Net vol | Net Sharpe | Max DD | DSR | OOS Sharpe | Bench Sharpe |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `shel-xom-transatlantic-rotation` | **candidate** | 1962–2026 | 73.4% | +8.51% | 16.73% | **+0.309** | −35.99% | **0.993** | **+0.550** | +0.419 |
| `shel-equity-bond-risk-parity` | rejected | 1984–2026 | 79.1% | +6.11% | 17.24% | +0.253 | −37.32% | 0.950 | +0.325 | +0.441 |
| `shel-vix-carbon-tail-vol-target` | rejected | 1990–2026 | 60.2% | +2.86% | 14.56% | +0.078 | −45.56% | 0.682 | +0.242 | +0.343 |
| `shel-dollar-headwind-regime` | rejected | 2006–2026 | 34.8% | +1.68% | 11.14% | +0.049 | −40.19% | 0.588 | +0.199 | +0.306 |
| `shel-gbp-adr-fx-regime` | rejected | 1984–2026 | 37.6% | +2.51% | 12.63% | −0.005 | −44.48% | 0.487 | +0.104 | +0.459 |
| `shel-eia-inventory-tightness` | rejected | 2011–2026 | 32.2% | +0.70% | 10.18% | −0.049 | −28.01% | 0.425 | +0.118 | +0.306 |
| `shel-ewu-location-momentum` | rejected | 1996–2026 | 39.4% | +0.25% | 12.29% | −0.105 | −35.81% | 0.281 | +0.083 | +0.314 |
| `shel-lng-integrated-gas-lead` | rejected | 1994–2026 | 41.3% | −0.63% | 12.01% | −0.196 | −66.39% | 0.133 | −0.038 | +0.341 |
| `shel-oil-crack-refining-proxy` | rejected | 1990–2026 | 29.4% | −0.19% | 10.37% | −0.227 | −47.43% | 0.086 | +0.008 | +0.355 |
| `shel-lag1-adr-reversion` | rejected | 1984–2026 | 29.6% | −0.75% | 10.48% | −0.337 | −85.27% | 0.014 | −0.140 | +0.464 |

## 6. Autopsy: why only transatlantic rotation survived

Four empirical lessons stand out from the 1-for-10 sweep:

1. **High time in market plus a second carry leg was the only way to survive dividend gravity.** The two monthly rotation rules—`shel-xom-transatlantic-rotation` (73.4% invested, DSR 0.993, `candidate`) and `shel-equity-bond-risk-parity` (79.1% invested, DSR 0.950, narrowly missing the 0.95 bar)—dominated every single-stock timing rule by more than +0.17 Sharpe. When `SHEL` lags, rotating into `XOM` keeps capital earning supermajor dividends instead of sitting idle in Treasury bills. That single difference cut maximum drawdown from −62.57% (`1/N` benchmark) to −35.99% while delivering a +0.550 Sharpe after Bolton and Kacperczyk's 2018 sample end. Even so, it failed StepM and the exposure-null test (`p = 0.924`), confirming that its edge is drawdown control rather than pure timing alpha over passive `1/N`.
2. **Every single-stock weekly macro gate lost to buy-and-hold on Sharpe.** Conditioning `SHEL` on `VIXCLS < 25` (+0.078), a falling trade-weighted dollar (+0.049), rising sterling (−0.005), falling US crude inventories (−0.049), `EWU` relative strength (−0.105), `LNG` lead (−0.196), or retail gasoline cracks (−0.227) all slashed `SHEL`'s −67.76% pandemic crash—`shel-eia-inventory-tightness` held drawdown to −28.01%—but none overcame the twin drag of sitting in cash 40% to 70% of the time and paying weekly turnover costs. Worse, two intuitively appealing proxies backfired economically: `GASREGW` retail pump prices lag crude crashes (so the ratio often expands during early oil bear markets), and `DTWEXBGS` strengthened during the 2022–2023 energy rally, sidelining the dollar filter during Shell's best five-year run (+21.46%/yr).
3. **The pre-1994 vendor bug nearly fooled a reversal strategy.** Look closely at `shel-lag1-adr-reversion`. Before Lehmann's `1986-12-31` sample split (508 bars), the daily 5-day pullback rule posted a dazzling **+2.362 Sharpe**—more than double buy-and-hold's +1.071. That entire early windfall came from buying Yahoo Finance's fake first-of-the-month −20% to −33% resets and riding the immediate bounce. Across the 10,071 trading days after 1986, out-of-sample Sharpe collapsed to **−0.140**, and 11.3% daily turnover ground the strategy down to −0.75%/yr and an −85.27% drawdown (DSR 0.014). Anyone who skips a raw-bar audit on legacy ADR data risks mistaking a vendor splice glitch for market-making alpha.
4. **Integrated oil majors resist single-factor timing.** Just like our 0-for-10 result on `XOM` and 0-for-10 result on `PBR`, Shell's integrated business model—upstream deepwater, global LNG trading, and refining—naturally hedges single-commodity shocks. When crude falls, refining margins often widen; when US crude stocks build, global LNG spreads can tighten. That internal diversification is great for a shareholder collecting 40%–50% of operating cash flow in dividends and buybacks, and brutal for narrow macro timing rules.

## 7. Practical takeaway

`SHEL` is best used as a core dividend-and-buyback energy holding or inside a low-turnover transatlantic majors rotation (`shel-xom-transatlantic-rotation`), not as a vehicle for weekly macro timing or daily mean reversion. Before building any further strategies on `SHEL`, two research upgrades matter most: adding a clean post-1994 data-quality guard in `open_familyoffice/storage/false_bars.py` to quarantine Yahoo Finance's pre-1994 splice artifacts, and registering European peers (`TTE`, `BP`), Brent crude (`BZ=F`), and European TTF gas so future tests measure Shell against its true transatlantic and LNG benchmarks.
