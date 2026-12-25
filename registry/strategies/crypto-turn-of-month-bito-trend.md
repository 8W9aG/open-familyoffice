# Crypto at the turn of the month through BITO, gated on a one-month trend

Draw `draw-1215082206`: a revise draw for a daily strategy in the crypto market, on `crypto-turn-of-month-bito`. This unit is the third trial in `family: crypto-turn-of-month`. This thesis was written and committed before any test.

## The claim

Hold `BITO` (the ProShares Bitcoin Strategy ETF, regulated NYSE Arca) during the canonical four-day turn-of-the-month window — the last trading day of each calendar month and the first three trading days of the next (`t = −1, +1, +2, +3`) — only when `BITO`'s trailing 21-trading-day (one-month) total return is strictly positive, and hold three-month US Treasury bills (`DTB3`) on all other days. Conditioning the turn-of-the-month entry on a positive trailing trend avoids bear-market month-end redemptions and cuts round-trip turnover roughly in half, earning a higher net Sharpe ratio and positive mean excess return over `BITO` bought and held after IBKR costs and UK tax.

## What failed in `crypto-turn-of-month-bito`, and what this revision changes

The `crypto-turn-of-month` family has two rejected trials:

1. **`crypto-turn-of-month` (trial 1)** held spot `BTC-USD` and `ETH-USD` on Coinbase Exchange during calendar days `[−1, +3]` (2015–2026). It returned −14.1%/yr (Sharpe −0.71 after moving to Coinbase prices, against the 1/N book's +0.89). Costs on Coinbase fees and range-estimated spreads consumed 175% of gross Sharpe, and after Kumar (2022)'s publication (`2022-03-18`), the window earned −0.15%/day before costs against +0.09%/day on other days.
2. **`crypto-turn-of-month-bito` (trial 2)** switched to `BITO` on NYSE Arca to eliminate Coinbase spot venue fees, holding `BITO` unconditionally on weekday days `[−1, +3]` (2021–2026). It failed more sharply: net return −22.1%/yr (Sharpe −1.19) against `BITO` held long (−13.7%/yr, Sharpe −0.08), max drawdown −74.8% against −77.9%, DSR 0.000 over 2 trials, and a negative gross return inside the window.

Two structural failures drove `crypto-turn-of-month-bito`'s loss:

- **Unconditional buying into bear-market month-ends.** Even though the rule was invested only 18.3% of days, it suffered a −74.8% drawdown because it bought `BITO` on every month-end straight through the 2022 crypto bear market and the 2025–2026 selloffs. Kumar (2022)'s 2015–2021 sample was almost entirely a secular bull market in which scheduled month-end retail purchases and fund subscriptions produced net inflows. In downtrends, calendar rebalancing flows reverse into redemptions, risk-limit cuts, and trend-following sales.
- **Twelve round trips per year against wide range-estimated spreads.** Because `BITO` has no registered quoted spread, the harness's range estimator charges about 0.5% per side (~1% per round trip), or roughly 12% a year when trading every single month regardless of regime.

This revision makes **one targeted change** to `crypto-turn-of-month-bito`: it keeps `BITO`, the canonical `[−1, +3]` weekday window, long-only sizing, and the default `BITO` benchmark, and adds a single trend gate requiring `BITO`'s trailing 21-trading-day total return (`price` with `dividends: reinvested`) to be above zero.

- Using `dividends: reinvested` is essential for `BITO`, which distributed USD 53.56/share across 46 monthly ex-dates over 2021–2026 (`bito-vol-managed.md`). Raw closes drop sharply on each ex-date and would falsely classify positive total-return months as downtrends.
- Choosing `lookback: 21` (one trading month) is fixed before testing without tuning: it matches the monthly turn-of-the-month rhythm, aligns with the 3-to-4-week crypto momentum horizon in Liu, Tsyvinski and Wu (2022) and the 21-day window of `bito-vol-managed`, and uses only one month of warm-up so that the entire 2022 bear market stays inside `BITO`'s five-year test sample (whereas a 252-day lookback would discard the entire 2021–2022 downturn).

This revision does **not** fix two other handicaps noted in `crypto-turn-of-month-bito`: `BITO`'s fills still pay range-estimated spreads (~1% per round trip) rather than its issuer's 0.10% quoted spread, and `BITO`'s monthly CME futures roll and cash distributions (taxed under UK dividend rules) still fall near month-end. In the parent's diagnostic, day `t = −1` averaged −0.98% (`t = −2.90`). Keeping the canonical `[−1, +3]` window avoids snooping trial 2's day-by-day diagnostic table while isolating whether regime conditioning rescues the calendar effect.

## The mechanism

Turn-of-the-month price pressure comes from calendar-scheduled capital flows: retail recurring purchases on payday, monthly crypto-fund subscriptions and redemptions, and systematic trend-following rebalances (Ogden 1990; McConnell and Xu 2008; Van Hemert 2014). In a volatile asset with deep bear regimes like bitcoin, the *sign* of month-end flows depends on the prevailing trend:

- **In uptrends (positive trailing one-month total return):** retail attention, momentum-chasing subscriptions (Liu, Tsyvinski and Wu 2022), and institutional risk-on allocations tilt month-end order flow toward net buying, lifting returns across the turn of the month.
- **In downtrends (non-positive trailing one-month total return):** investor redemptions, margin/risk-limit reductions, and month-end trend-following rebalances (Van Hemert 2014) tilt month-end flow toward net selling. Staying in three-month Treasury bills during downtrend month-ends avoids both the adverse flow and the ~1% round-trip spread cost.

Who loses to the rule: scheduled buyers who deploy cash on fixed calendar days during uptrends regardless of short-term price impact, and unconditional calendar or buy-and-hold investors who absorb bear-market month-end selling waves.

Reasons the test may still fail: (1) post-publication decay after Kumar (2022) (`2022-03-18`; McLean and Pontiff 2016; Falck, Rej and Thesmar 2022) may have eliminated even uptrend turn-of-the-month returns in 2022–2026; (2) ~1% range-estimated round-trip spread drag on `BITO` plus UK dividend tax on monthly distributions may still exceed a four-day edge even at half the turnover; and (3) a 21-day gate checked daily inside a four-day window can occasionally whipsaw if the trailing return crosses zero mid-window.

## The sources

- **Kumar, S. (2022).** Turn-of-the-month effect in cryptocurrencies. *Managerial Finance* 48(5): 821–829. <https://doi.org/10.1108/MF-02-2022-0084>. Main source, inherited from `crypto-turn-of-month` and `crypto-turn-of-month-bito` (literature issue #1644). Its sample runs "from August 2015 to August 2021" with no exact end day, so the spec sets only `published: 2022-03-18`.
- **Liu, Y., Tsyvinski, A. and Wu, X. (2022).** Common risk factors in cryptocurrency. *Journal of Finance* 77(2): 1133–1177 (reviewed in `docs/literature/crypto-risk-factors.md`, NBER working paper w25882, May 2019; sample 2014–2018). Documents 1-to-4-week momentum concentrated in larger cryptocurrencies.
- **Van Hemert, O. (2014).** *The MOM-TOM Effect: Detecting the Market Impact of CTA Trading*. SSRN Working Paper #2515900 (sample through March 2014; cited in `commodity-etf-mom-tom.md`). Motivates conditioning turn-of-the-month flows on trailing trend direction.
- **Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum. *Journal of Financial Economics* 104(2): 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- **McLean, R. D. and Pontiff, J. (2016).** Does academic research destroy stock return predictability? *Journal of Finance* 71(1): 5–32 (reviewed in `docs/literature/post-publication-decay.md`), and **Falck, A., Rej, A. and Thesmar, D. (2022).** When do systematic strategies decay? *Quantitative Finance* 22(11): 1955–1969 (reviewed in `docs/literature/strategy-decay.md`), predicting sharp post-publication attenuation.
- **Lakonishok, J. and Smidt, S. (1988)** (#1313), **McConnell, J. J. and Xu, W. (2008)** (#1314), **Ogden, J. P. (1990)** (#1647), **Vasileiou, E. (2023)** (#1645), and **Kinateder, H. and Papavassiliou, V. G. (2021)** (#1646), as cited in `crypto-turn-of-month`.

## What the dependency graph says

`BITO` has no ticker research report in `docs/tickers/`, so there is no section 4 to read, and `registry/graphs/suggested-edges.json` (`all-2020-01-01`) contains no edges onto `BITO` (which launched in October 2021). This rule reads only `BITO`'s own total-return price history and the weekday calendar, so it uses no edge from the dependency graph.

## The exact rule

- **Ticker:** `BITO` (ProShares Bitcoin Strategy ETF, regulated NYSE Arca, Yahoo Finance daily bars).
- **Horizon:** `daily`.
- **Family:** `crypto-turn-of-month` (trial 3 of the family).
- **Parameters (none tuned):**
  - `end_days: 3`
  - `start_days: 1`
  - `lookback: 21`
  - `zero: 0`
- **Score (`score`):** `price` with `dividends: reinvested`.
- **Condition (`when`):** `(month_end(weekdays) <= $end_days or month_start(weekdays) <= $start_days) and return(price(dividends=reinvested), lookback) > $zero`.
  - Under the harness's daily timing (`registry/README.md`, *When a rule acts*), acting on trading day `d` reads bars closed through `d − 1`, fills at `d`'s close, and earns `d + 1`'s return.
  - Thus the calendar clause matches `crypto-turn-of-month-bito` exactly (holding `t = −1, +1, +2, +3`), and the trend clause requires `BITO`'s trailing 21-trading-day reinvested total return through `d − 1` to be strictly positive.
- **Sizing:** `weights: equal`, `side: long` (100% `BITO` when both conditions hold; 100% `DTB3` three-month US Treasury bills otherwise).
- **Benchmark:** the default, `BITO` bought and held (matching `crypto-turn-of-month-bito`), with `BTC-USD` checked automatically as the market competitor.

## The result expected, and what refutes it

- **Expected:**
  - Time in market and turnover fall roughly in half relative to `crypto-turn-of-month-bito` (from ~18.3% of days to roughly 8%–11%), and maximum drawdown shrinks materially from −74.8% by sitting in bills during bear-market month-ends.
  - Before costs, `BITO`'s mean daily total return inside uptrend turn-of-the-month windows exceeds its mean daily return inside downtrend turn-of-the-month windows.
  - For the thesis to pass as a tradable strategy, net Sharpe ratio must beat `BITO` bought and held, mean excess return over `BITO` after costs and UK tax must be positive (including after `2022-03-18`), costs must stay inside Carver's one-third trading-speed limit, and DSR over 3 family trials must reach 0.95. Given five years of mostly post-publication data and ~1% range-estimated round-trip spreads, **rejection is the likelier verdict**.
- **Refuted if:**
  - Net Sharpe ratio is at or below `BITO` bought and held, or mean excess return over `BITO` (or after `2022-03-18`) is at or below zero, or DSR over 3 trials falls below 0.95, or
  - Costs still exceed Carver's one-third limit of gross Sharpe, or
  - Even before costs, uptrend turn-of-the-month windows fail to earn more per day than downtrend turn-of-the-month windows or non-turn-of-the-month days.
