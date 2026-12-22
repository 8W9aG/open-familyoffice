# From USD 6 to USD 292 to USD 74: What a Quantitative Deep Dive on Sandisk (SNDK) Teaches About Memory Cycles

Sandisk Corporation (`NASDAQ: SNDK`) compressed an entire semiconductor supercycle into 22 months of public trading. Western Digital spun off the pure-play NAND flash maker in February 2025. Split-adjusted shares opened regular trading at USD 6.07, climbed past USD 291.88 in June 2026, and fell 74.78% to USD 73.61 in November. They closed at USD 96.55 on 2026-12-17, still a USD 110 billion company trading USD 13.5 billion a day. We reviewed eight empirical finance literatures, audited our repository records for `SNDK`, and mapped ten testable strategies around its memory-cycle structure.

## The SNDK arc and operating leverage

In fiscal 2026, Sandisk's revenue jumped 175% year over year, from USD 7.36 billion to USD 20.25 billion. Bit shipments rose only in the mid-teens percent. Almost the entire expansion came from NAND average selling prices, led by AI data center SSD demand (+437% in fiscal 2026 and +1,685% in Q1 fiscal 2027). Non-GAAP gross margins reached roughly 85%, and long-term debt dropped to zero in April 2026.

That margin surge reflects extreme fixed-cost leverage. Sandisk sources almost all wafers from Flash Ventures, its 49.9% Japanese joint venture with Kioxia, extended through 2034 with USD 1.165 billion in payments. Sandisk pays half of the joint venture's fixed costs regardless of wafer volume. When NAND prices surge, incremental revenue flows straight into operating income. When prices roll over, fixed-cost absorption reverses just as fast.

Management responded with two structural moves. First, it signed multi-year supply agreements covering roughly half of fiscal 2027 bits and two-thirds of fiscal 2028 bits. Second, the board authorized USD 20 billion in share buybacks, repurchasing USD 5.0 billion in one quarter with USD 10.5 billion remaining. Yet equity markets did not wait for accounting earnings to fall. After `SNDK` peaked on 2026-06-25—the session after Micron (`MU`) reported results—it fell 6.81% after its August release and 13.47% after its October release despite record profits.

## What the empirical literature predicts

Eight peer-reviewed research streams frame systematic trading around `SNDK`:

- **Spin-off re-rating:** Cusatis, Miles, and Woolridge (1993, *Journal of Financial Economics*) find positive matched-firm returns for 24 to 36 months after tax-free spin-offs. Western Digital's two debt-for-equity exchanges of its 19.9% stake created discrete overhang events inside that window.
- **Memory learning curves and capacity lags:** Irwin and Klenow (1994, *Journal of Political Economy*) estimate 20% memory learning rates that concentrate supply into an oligopoly with 18-to-24-month fab lags.
- **Buybacks versus capex:** Ikenberry, Lakonishok, and Vermaelen (1995) document multi-year underreaction to open-market buybacks, while Titman, Wei, and Xie (2004) show that heavy capital investment predicts weak future returns.
- **Cross-firm earnings lead-lag:** Cohen and Frazzini (2008, *Journal of Finance*, #2320) show that news about economically linked firms diffuses slowly. `MU` correlates 0.778 with `SNDK` and files earnings five to seven weeks earlier each quarter.
- **Peak-cycle earnings divergence:** Post-earnings drift (Bernard and Thomas, 1989) breaks down in deep cyclicals when falling prices on record profits signal forward pricing pressure.
- **Splits and index inclusion:** Ikenberry, Rankine, and Stice (1996, #1369) find positive post-split drift, while Petajisto (2011, #1366) documents post-inclusion reversion. `SNDK` joined the S&P 100 on 2026-09-19 (then fell 55.6%) and split 8-for-1 on 2026-11-20.
- **Attention and filing text:** Barber and Odean (2008) link attention surges to overheating, and Cohen, Malloy, and Nguyen (2020) link 10-K text changes to future returns. `SNDK`'s GDELT article share peaked in 2026Q3 as the stock topped, while fear rose in 2026Q4.
- **High-beta volatility management:** Frazzini and Pedersen (2014) and Moreira and Muir (2017) show that inverse-variance scaling improves risk-adjusted returns on high-beta assets. `SNDK` carries a 2.76 beta to `SPY`.

## What the repository already knows

In `open-familyoffice`, 59 strategies touch `SNDK` or `SPINCO-2023554`, though none trade `SNDK` alone. Most read S&P 100 constituents and only saw `SNDK` after 2026-09-19. Among those shared-pool rules, `accruals-sp100` (net Sharpe 1.02), `share-count-shrink-sp100` (0.81), `gross-profitability-sp100` (0.79), and `sp100-attention` (0.79) hold `candidate` status.

Our data audit also flagged four constraints that any backtest must respect:

- **Short standalone history:** 463 daily bars hold one boom and one crash, so rules must be validated across S&P 100 and semiconductor peers (`MU`, `LRCX`, `AMAT`, `WDC`).
- **Split-day bar overwrite (#3562):** Yahoo Finance's action-only split row on 2026-11-20 overwrote that day's prices, merging two sessions (−16.05% and +10.69%) into one −7.08% return.
- **Split discontinuities in filings:** `sec-xbrl` share counts before 2026-10-30 are pre-split, while Form 4 counts switch to post-split after 2026-11-20.
- **Zero insider buys:** Form 4 filings record USD 137.0 million in insider sales in 2026 and zero open-market purchases.

## Ten testable strategies around SNDK

Ten concrete rules translate this research into testable `open-familyoffice` hypotheses:

1. **MU-leads-SNDK earnings diffusion:** Trade `SNDK` (hedged against `SPY` or `SMH`) in the sign of `MU`'s excess earnings-day return until `SNDK`'s own release.
2. **Memory-versus-equipment pairs:** Trade cointegrated 63-day log-price residuals of `SNDK` against `MU`, `LRCX`, and `AMAT`, gated by a rolling correlation floor.
3. **Volatility-managed memory trend:** Combine a 63-day trend filter with Moreira-Muir inverse-variance sizing across registered semiconductor stocks to cut high-beta drawdowns.
4. **Post-split drift basket:** After fixing #3562, hold S&P 100 forward splits for 12 months from day two post-split and separate splits after drawdowns from splits at highs.
5. **Post-S&P 100 inclusion fade:** Fade new S&P 100 additions that enter in the top quintile of trailing 126-day returns over the next 60 sessions.
6. **Peak-cycle earnings-price divergence:** Among S&P 100 firms with year-over-year EPS growth above 100%, avoid or rotate out of names that drop more than 5% on earnings day.
7. **Share-count shrink minus asset growth:** Rank quarterly on split-adjusted net buyback yield minus total asset growth to reward disciplined memory capital allocation.
8. **Post-spin-off overhang clearing:** Enter `spin-offs` names ten sessions after parent debt-for-equity secondary sales clear and short-term realized volatility subsides.
9. **GDELT attention-exhaustion overlay:** Cut exposure when rolling article share exceeds +2.5 standard deviations after sharp rallies, and re-enter when fear spikes and momentum stabilizes.
10. **Earnings-window collar overlay:** Fund 15% out-of-the-money protective puts with 25%–30% out-of-the-money calls across `MU` and `SNDK` earnings windows to cap single-day gap risk.

## Takeaway heading into 2027

`SNDK` is no longer a neglected spin-off, nor is it priced like a riskless AI compounder. Its next test is whether multi-year NAND contracts and USD 10.5 billion in remaining buybacks can floor margins if hyperscale storage demand pauses. For systematic work in this repository, the immediate path is clear: fix the split-day bar bug (#3562), complete the open literature reviews (#1366, #1369, #2320), and test these cross-sectional rules across the full semiconductor and S&P 100 universe rather than overfitting one 22-month boom-and-bust.
