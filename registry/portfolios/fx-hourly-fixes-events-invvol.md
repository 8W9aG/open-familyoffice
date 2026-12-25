# Four hourly currency fixing and event rules under inverse volatility

Draw `draw-1215045703`: an explore draw for an hourly portfolio in the fx market (the registry's first hourly fx portfolio), with the weighting `inverse_volatility`. This thesis is committed before any test.

## The claim

Combining four hourly G10 currency sleeves that act on distinct calendar, fixing, and macro-event clocks — European and London fixing reversals (`usd-fix-reversal-euro-pound`), Tokyo gotobi fixing demand (`usdjpy-gotobi-tokyo-fix`), pre-FOMC rate-expectation drift (`fomc-dollar-expected-move`), and Monday weekend-gap reversal (`fx-weekend-gap-reversal`) — under ex-ante `inverse_volatility` weighting over a trailing 480-bar window (~20 FX trading days) diversifies across mostly time-disjoint return streams, nets overlapping orders on `EURUSD`, `GBPUSD`, and `USDJPY` before IBKR FX fees and spreads, and improves net risk-adjusted return over bills relative to both the best standalone sleeve and naive `1/N` equal weighting.

## The members, and how they were chosen

The draw suggested four strategies (`usd-fix-reversal-euro-pound`, `crypto-lending-standards`, `fil-btc-own-trend-gate`, `gold-out-after-stock-shock`) and the weighting `inverse_volatility`. Because the draw is for an hourly portfolio in the fx market and the registry has no hourly fx portfolio yet, all four sleeves chosen are hourly fx strategies on standard G10 dollar pairs:

- `usd-fix-reversal-euro-pound` (drawn suggestion; revision of `usd-european-fix-reversal`): holds `EURUSD` and `GBPUSD` short from 08:00 to 14:00 Frankfurt time (pre-ECB fix) and long from 16:00 to 22:00 London time (post-London fix), else bills. Active about 50.4% of hours.
- `usdjpy-gotobi-tokyo-fix`: holds `USDJPY` long from 09:00 to 10:00 Tokyo time (00:00 to 01:00 UTC) on Japanese settlement (gotobi) days and month-end, else bills. Active about 0.9% of hours on a clock disjoint from the European and London fixes.
- `fomc-dollar-expected-move` (latest revision of `fomc-eurusd-dollar-short`): for 48 hours before each scheduled FOMC statement, holds `EURUSD` and `GBPUSD` long when FRED's `T3MFF` spread is −0.125 points or less (expected cut) and short when it is +0.125 or more (expected rise), else bills. Active about 3.8% of hours and shares `EURUSD` and `GBPUSD` with `usd-fix-reversal-euro-pound`, allowing order netting.
- `fx-weekend-gap-reversal`: fades weekend gaps larger than 0.2% across the seven G10 pairs (`EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDJPY`, `USDCHF`, `USDCAD`) for the first 24 hourly bars of the week, else bills. Active about 11.2% of hours, overlapping `EURUSD`, `GBPUSD`, and `USDJPY` on Mondays so trades net before costs.

I read the published standalone records of the registry's 14 hourly fx strategies before selecting the three peer sleeves (every one of the 14 is rejected alone), so the selection is not blind.

Left out:

- `crypto-lending-standards` (quarterly, crypto), `fil-btc-own-trend-gate` (daily, crypto), and `gold-out-after-stock-shock` (daily, commodities/equities), the draw's three non-fx suggestions. Mixing daily or quarterly non-fx sleeves whose histories begin in 2004–2021 with Yahoo's 2024–2026 hourly fx bars creates a multi-decade daily-plus-hourly span where the fx sleeve sits in bills before 2024 and the daily sleeves show zero return on 23 of every 24 hourly bars, distorting hourly volatility weighting (as observed in `bonds-hourly-events-credit-minvar`).
- `chf-jpy-us-afternoon` and `fx-hourly-shock-reversal`: both trade inverse tickers (`CHFUSD`, `JPYUSD`, `CADUSD`) rather than `USDCHF`, `USDJPY`, and `USDCAD`, which would prevent cross-sleeve order netting in the harness.
- `eurusd-us-hours` / `eurusd-us-hours-timed`: holds `EURUSD` during US hours, overlapping the post-London leg of `usd-fix-reversal-euro-pound` without adding a distinct catalyst.
- `aud-nzd-sydney-hours-*` and `fx-intraday-momentum-us-close`: session-drift and intraday-momentum rules rather than fixing or event catalysts.
- Earlier revisions of included families (`usd-european-fix-reversal` and `fomc-eurusd-dollar-short`): one representative per family.

## The mechanism

- **Four distinct intraday order-flow catalysts:**
  - *European and London fixes* (`usd-fix-reversal-euro-pound`, Krohn, Mueller and Whelan 2021): dealers absorb predictable institutional dollar buying before the ECB and WMR fixes and unwind inventory afterward. The counterparties who lose are asset managers and corporate hedgers paying immediacy at benchmark fixes.
  - *Tokyo gotobi fix* (`usdjpy-gotobi-tokyo-fix`, Ito and Yamada 2016): Japanese importers buy dollars into the 09:55 Tokyo fix on settlement days (5th, 10th, 15th, 20th, 25th, 30th, and month-end), pushing `USDJPY` higher ahead of the fix.
  - *Pre-FOMC monetary-policy drift* (`fomc-dollar-expected-move`, Karnaukh 2018): when short-term US rates price a likely FOMC target change, informed order flow moves the dollar in the expected direction over the 48 hours before the announcement.
  - *Weekend-gap overreaction* (`fx-weekend-gap-reversal`, Dao, McGroarty and Urquhart 2016): thin Sunday-open liquidity amplifies weekend news gaps; patient liquidity providers earn a reversal over the first 24 trading hours of the week from traders crossing wide Monday-open spreads.
- **Inverse-volatility weighting and clock multiplexing:** Under `portfolios.weights` (`inverse_volatility`, `window: 480`), each sleeve's ex-ante volatility is estimated from its current target book applied to the trailing 480 hourly closes (~20 trading days of 24-hour fx bars), using no mean-return estimates (DeMiguel, Garlappi and Uppal 2009). Any sleeve currently in bills receives weight 0, and active weights sum to 1. Consequently:
  - When a single sleeve is active, it receives 100% of capital, turning `inverse_volatility` into a time multiplexer across disjoint clocks.
  - When two or more sleeves are active simultaneously (for example, Monday European fixes overlapping weekend-gap reversal, or a pre-FOMC window overlapping daily fixes), `inverse_volatility` equalizes their marginal risk contributions under equal correlation (exact equal risk contribution for two sleeves; Maillard, Roncalli and Teïletche 2010).
- **Order netting:** All seven G10 pairs share one consistent quoting convention, with quoted spreads of 1 bp on `EURUSD`, `GBPUSD`, and `USDJPY`, 2 bp on `AUDUSD`, `USDCHF`, and `USDCAD`, and 3 bp on `NZDUSD`. Opposing or aligned positions on `EURUSD`, `GBPUSD`, and `USDJPY` net before IBKR FX spreads and minimum commissions (`ibkr-fx`).

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021), "Foreign Exchange Fixings and Returns Around the Clock", sample end `2019-12-31` (from `usd-fix-reversal-euro-pound`, tracked in issue #1740).
- Ito, T. and Yamada, M. (2016), "Puzzles in the Forex Tokyo 'Fixing': Order Imbalances and Biased Pricing by Banks", sample end `2013-12-31` (from `usdjpy-gotobi-tokyo-fix`, tracked in issue #1876).
- Karnaukh, N. (2018), "The Dollar Ahead of FOMC Target Rate Changes", sample end `2015-12-31`, published `2018-07-26` (from `fomc-dollar-expected-move`, tracked in issue #2325).
- Dao, T. M., McGroarty, F. and Urquhart, A. (2016), "A calendar effect: Weekend overreaction (and subsequent reversal) in spot FX rates", published `2016`, no stated sample end (from `fx-weekend-gap-reversal`, tracked in issue #2482).
- Maillard, S., Roncalli, T. and Teïletche, J. (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), "Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?", reviewed in `docs/literature/optimal-versus-naive-diversification.md`.

A portfolio spec has no `source` field, because no published paper tests this combination of the four sleeves; the whole 2024–2026 sample is in sample for the combination, while each member's after-source check stays in its own record.

## What the dependency graph says

None of the seven G10 pairs traded by this portfolio (`EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDJPY`, `USDCHF`, `USDCAD`) has a ticker research report in `docs/tickers/` (only `CADUSD.md` exists among fx tickers). In the 2020 dependency graph build (`registry/graphs/suggested-edges.json`, `all-2020-01-01`), daily and monthly Granger edges point onto five of the seven pairs:

- `EURUSD`: `6E=F` (lag 3 days, +), `DX-Y.NYB` (lag 3 days, −), and `fred/DEXUSEU` (lag 3 days, +).
- `USDJPY`: `fred/DEXJPUS` (lag 4 days, +), `MGC=F` (lag 2 days, −), and `MO` (lag 2 days, −).
- `USDCHF`: `fred/IR3TIB01USM156N` (lag 2 months, +), `fred/DEXSZUS` (lag 4 days, +), and `fred/IR3TIB01AUM156N` (lag 4 months, +).
- `AUDUSD`: `fred/CP0000EZ19M086NEST` (lag 3 months, −) and `fred/IR3TIB01NZM156N` (lag 4 months, −).
- `NZDUSD`: `ENZL` (lag 4 days, +).
- None reaches `GBPUSD` or `USDCAD`.

This portfolio uses none of those edges: all four sleeves act on hourly intraday clocks, scheduled macro announcements, and weekend breaks rather than multi-day or multi-month cross-series lags.

## The exact rule

- Holdings: `fomc-dollar-expected-move`, `fx-weekend-gap-reversal`, `usd-fix-reversal-euro-pound`, and `usdjpy-gotobi-tokyo-fix`, each executed by its own registered spec.
- Weighting: `inverse_volatility`, `window: 480` hourly bars (~20 trading days of 24-hour fx data), fixed before the test. Any sleeve currently in bills gets weight 0; active sleeves are weighted by $1/\sigma$ of their current book's trailing 480 hourly returns, summing to 1. When no sleeve is active, weights fall back to equal and the book holds bills.
- Horizon: `hourly` (all four holdings are hourly).
- Execution, carry, tax, and benchmarks: evaluated through `scripts/backtest_portfolios.py --only fx-hourly-fixes-events-invvol` (currency fills pay `ibkr-fx` fees and quoted spreads of 1–3 bp; held pairs earn daily short-rate carry from FRED; idle cash earns `DTB3`; runs before tax because sleeves hold short positions; default benchmark is union buy-and-hold of the seven pairs, compared alongside `DTB3` bills, each standalone sleeve, and the `1/N` equal-weight baseline of the same four sleeves).

## The result expected, and what refutes it

Expected: pairwise hourly correlations across the four sleeves near zero because their active windows rarely overlap. However, because all four sleeves are rejected standalone on Yahoo's ~730-day hourly sample and `usd-fix-reversal-euro-pound` is active 50.4% of hours with heavy standalone losses (−17.5% a year, 52.9% of capital in costs), I expect the combined portfolio to be **rejected** by the harness (negative net Sharpe over bills and DSR well below 0.95). The diagnostic question is whether inverse-volatility time-multiplexing and cross-sleeve netting improve net Sharpe over bills relative to the best standalone sleeve (`fomc-dollar-expected-move`) or relative to `1/N` — or whether giving 100% weight whenever a single sleeve is open lets `usd-fix-reversal-euro-pound` consume most of the book's risk and turnover, causing `inverse_volatility` to lose badly to static `1/N` (which caps the fix sleeve at 25% of capital).

Refuted if:

- the portfolio's net Sharpe ratio over bills is not above the best standalone sleeve's net Sharpe ratio over bills,
- or `inverse_volatility` trails the `1/N` equal-weight portfolio of the same four sleeves on net Sharpe ratio over bills,
- or the deflated Sharpe ratio is below 0.95.
