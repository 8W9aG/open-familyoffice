# Back Italy and Greece favourites when the best bookmaker beats Shin consensus odds

Draw `draw-1207165643`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## In brief

- **Claim:** In Italy and Greece, a favourite priced above Shin-de-margined consensus odds earns more than its cost.
- **Rule:** Bet 1% on a favourite in I1 or G1 when the best eligible bookmaker beats Shin-adjusted market average odds.
- **Result:** Sharpe +0.43 and +3.2% a year, against bills' +1.7% a year, from 2005 to 2026, with a drawdown of 10.9%; rejected.

## What failed before

The family has three earlier trials, all rejected:

- `football-favourites-best-price` backed favourites (`<= 1.67`) across England's four divisions and lost 1.8% per unit staked (CLV `-0.9%`). Angelini and De Angelis (2019) had already found the English market efficient.
- `football-favourites-southern-europe` moved to the three southern European leagues where Angelini and De Angelis reported profitable best-odds ranges: Italy (`I1`, `<= 1.67`), Spain (`SP1`, `1.09` to `3.12`), and Greece (`G1`, `<= 2.08`). It lost 1.2% per unit staked over 17,618 bets (CLV `-1.2%`, DSR `0.08`). Spain took 66% of the bets (11,561) and lost 2.1% (`t = -2.11`), while Italy (`+0.5%`) and Greece (`+0.6%`) were near zero.
- `football-favourites-pinnacle-value` revised `football-favourites-southern-europe` by requiring the best soft-bookmaker price to beat Pinnacle's basic-normalised fair odds. That flipped closing line value from `-1.2%` to `+2.4%` (65.2% beat the close). Yet it still lost 0.8% per unit staked (DSR `0.46`) for three structural reasons:
  1. **Spain stayed in the rule.** As `docs/literature/football-betting-efficiency.md` noted before any test, Spain's best-odds slope in Angelini and De Angelis (2019) is not significant (`beta = 0.0327, p = 0.14`); the paper counted Spain only through an uncorrected pointwise band whose range (`1.09` to `3.12`) extends well into underdogs. Spain took 71% of the bets (815 of 1,152) and lost 2.6%, swamping Italy (`+4.4%`, 205 bets) and Greece (`+2.0%`, 132 bets).
  2. **Basic proportional normalisation misprices favourites.** Dividing implied probabilities by the booksum spreads margin proportionally across all outcomes. Shin's (1993) method removes more margin from longshots and less from favourites (Štrumbelj 2014). Basic normalisation understates a favourite's true probability and overstates an underdog's.
  3. **Pinnacle-only coverage shrank the sample.** Pinnacle enters the files only in 2012/13 and becomes stale from 23 July 2025, leaving just 337 bets across Italy and Greece (standard error near 3 percentage points).

This revision addresses all three failures without adding any tuned parameter. It restricts the universe to the two registered leagues where Angelini and De Angelis (2019) found both a significant best-odds slope and a profitable favourite range (`I1` and `G1`), and replaces the Pinnacle basic-normalisation filter with Shin-de-margined market consensus probabilities from `Avg` (`BbAv` from 2005/06 to 2018/19 and `Avg` from 2019/20 onward).

## The claim

In Serie A (`I1`) and the Greek Super League (`G1`), backing a home or away favourite whose best pre-match price among eligible individual bookmakers falls within Angelini and De Angelis's (2019) league bound (`<= 1.67` in `I1`, `<= 2.08` in `G1`) and exceeds the Shin-de-margined market consensus fair odds (`Avg`) earns a positive return per unit staked and positive closing line value. That edge holds after 2017, the end of the paper's sample.

## The mechanism

Two mechanisms reinforce one another here:

1. **Favourite–longshot bias in thinner Southern European markets.** Recreational bettors overpay for longshots, so bookmakers load more margin onto longshots and less onto favourites (Shin 1991, 1993; Snowberg and Wolfers 2010). Angelini and De Angelis (2019) found significant best-odds slopes in Italy (`p = 0.017`) and Greece (`p = 0.003`, the only league among 11 to survive Bonferroni correction).
2. **Wisdom-of-crowds consensus with Shin de-margining.** Across 30 to 40 bookmakers, the pre-match average price (`Avg`) aggregates information better than any single recreational book (Kaunitz, Zhong and Kreiner 2017). Converting `Avg` via Shin's model (`open_familyoffice.betting.odds.probabilities`; Štrumbelj 2014) yields sharper favourite probabilities than basic normalisation because it assigns the booksum margin disproportionately to longshots. When an individual bookmaker posts a slower or shaded favourite price above that Shin fair price, the bettor captures positive expected value at that bookmaker's expense.

The ones who lose are slow or promotional individual bookmakers posting stale favourite prices above consensus, alongside recreational longshot bettors funding the asymmetric margin. The main risk to the claim is that `Avg` is a pre-closing average rather than a closing sharp price, that margins compressed after 2017 (reducing opportunities), and that outlier quotes can reflect stale or voidable prices or lead soft bookmakers to limit winning accounts.

## The sources

- **Angelini, G. and De Angelis, L. (2019),** "Efficiency of online football betting markets", *International Journal of Forecasting* 35(2), pp. 712–721 (`docs/literature/football-betting-efficiency.md`). Sample end: February 2017 (`2017`). Published: `2019`. Supplies the two statistically significant leagues with profitable best-odds ranges: Italy (`beta` significant at `p = 0.017`, odds `<= 1.67`) and Greece (`p = 0.003`, odds `<= 2.08`). The backtest is split at `2017`.
- **Štrumbelj, E. (2014),** "On determining probability forecasts from betting odds", *International Journal of Forecasting* 30(4), pp. 934–943 (`docs/literature/shin-betting-odds.md`). Sample end: 2011/12 (`2012`); published `2014`. Shows Shin's (1993) inversion outperforms basic normalisation across bookmakers and football leagues, and motivates `open_familyoffice.betting.odds.probabilities`.
- **Kaunitz, L., Zhong, S. and Kreiner, J. (2017),** "Beating the bookies with their own numbers — and how the online sports betting market is rigged", arXiv:1710.02824 (`docs/literature/beating-the-bookies.md`). Sample end: 2016; published 2017. Uses the bookmakers' average price (`Avg`) as the fair-value consensus to identify outlier quotes.
- **football-data.co.uk** (`docs/literature/football-data.md`): `BbAv` (2005/06–2018/19) and `Avg` (2019/20 onward) are normalised to `Avg.pre.{H,D,A}` in `open_familyoffice/data/markets/football.py`. Pinnacle (`PS`) odds became systematically out of date on 23 July 2025.

## The exact rule

- **Tickers:** `I1` (Serie A) and `G1` (Greek Super League) from `football-data.co.uk`, on pre-closing odds (Friday afternoon for weekend fixtures, Tuesday afternoon for midweek fixtures).
- **Consensus fair probabilities:** Read `Avg`'s pre-closing three-way odds (`Avg.pre.H`, `Avg.pre.D`, `Avg.pre.A`). If any price is missing or `<= 1`, or if the booksum `sum(1 / o)` is below `1.0`, emit no forecast and place no bet on that fixture. Otherwise compute Shin probabilities `fair, _ = odds.probabilities(avg_quote, method="shin")`.
- **Eligible individual bookmakers:** The 14 individual bookmakers in `football_favourites_best_price.BOOKS` (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`), excluding `Avg`, `Max`, and the Betfair exchange (`BF`, `BFE`). On fixtures played on or after `2025-07-23` (`PINNACLE_STALE_FROM`), exclude `PS` so stale Pinnacle quotes are never bet.
- **Bet rule:** Among eligible bookmakers with all three pre-match prices on the fixture, take the highest home odds and the highest away odds. Place one unit (`unit_stake: 0.01`, 1% of bankroll) on a team at its best bookmaker's price when:
  1. `price <= max_odds` for its league (`I1_max_odds: 1.67`, `G1_max_odds: 2.08`), and
  2. `price * fair[outcome] > 1.0 + min_edge`, with `min_edge: 0.0`.
  Draws are not bet.
- **Forecast for the scoring checks:** The Shin consensus probabilities `fair`.
- **Benchmark:** `cash` (`DTB3`). Split at the main source's sample end (`2017`).

## The result expected, and what refutes it

Expected: a substantially larger bet count in Italy and Greece than `football-favourites-pinnacle-value`'s 337 bets (because `Avg` spans 2005/06 through 2026 rather than 2012/13 to July 2025), positive closing line value, and a small positive return per unit staked (roughly `+1%` to `+3%`) that is cleaner than `football-favourites-southern-europe`'s `-1.2%`. However, because this is the fourth trial in the family and market margins compressed after 2017, the deflated Sharpe ratio and StepM test against bills may still fail to clear the candidate bar.

The claim is refuted if the return per unit staked is at or below zero, if the return after 2017 is at or below zero, if mean closing line value is at or below zero, or if the deflated Sharpe ratio (counting all four trials in the family) or StepM fails the harness gate.

## The result

The test: `uv run python scripts/backtest.py football-favourites-shin-consensus --family` on `I1` and `G1` (`football-data`, synced from the Modal Volume so `BbAv` and `Avg` span 2005/06 through 2025/26). The run covered 2005-08-27 to 2026-05-24 (2,460 match dates, 8,666 fixtures with closing odds, 461 bets) and refreshed all three earlier trials in `family: football-favourites-best-price`. None of their verdicts changed; all four trials in the family are rejected.

**Verdict label: rejected.** This revision is the first trial in the family to beat bills (`+3.2%` a year against `DTB3`'s `+1.7%` a year; `+90.5%` total vs `+43.1%`), to earn a positive return per unit staked (`+6.45%`, SE `3.32%`, `t = +1.94`), and to pass both the `closing line value` check (`+1.65%`, `61.7%` beating close) and the `after the source` check (`Sharpe +1.13` after 2017). It is rejected because it failed three gating checks: the deflated Sharpe ratio (`0.709` against `0.95` over 4 trials), StepM at 10% FWER, and the `position` gate (`0.19%` mean gross exposure against the `1%` floor, holding cash on 84.2% of match dates).

| Measure | Value | Reference |
| --- | --- | --- |
| Bets | 461 | Parent `football-favourites-southern-europe`: 17,618; `pinnacle-value`: 1,152 |
| Return per unit staked | +6.45% (SE 3.32%, t +1.94) | Random null: -10.69%; favourite at average price: -3.67%; mean margin: 6.71% |
| Mean closing line value | +1.65% | 61.7% of 334 bets beat closing odds (parent: -1.18%, 43.2%) |
| Bankroll return, a year | +3.2% (+90.5% total) | Bills (`DTB3`): +1.7% (+43.1% total) |
| Bankroll excess Sharpe ratio | +0.43 | Parent: -0.36; `pinnacle-value`: -0.06; `best-price`: -0.44 |
| Max drawdown | -10.9% | Parent: -92.4%; `pinnacle-value`: -41.2% |
| Mean gross exposure | 0.19% | Gate floor: 1.00%; time in market: 15.8% |
| Deflated Sharpe ratio | 0.709 | Level 0.95, over 4 family trials |
| Log score | 0.9479 | Shin closing: 0.9415 (DM `z = +6.71`, `p = 0.000`, `n = 8,666`) |
| Brier score | 0.5625 | Shin closing: 0.5585 (DM `z = +6.49`, `p = 0.000`, `n = 8,666`) |
| After 2017 (`after the source`) | Sharpe +1.13, excess +0.003%/period | Bills Sharpe +3.24 across 1,172 periods; passed |

### Decomposition by league, era, and bookmaker

A replay of the exact same rule on the same matches reproduces the harness's 461 bets and `+6.45%` ROI (`70.3%` hit rate; mean pre-match edge over Shin fair odds `+1.46%`).

| League | Bets | Hit rate | To 2017 | After 2017 | All | Mean CLV (beat %) |
| --- | --- | --- | --- | --- | --- | --- |
| `I1` (<= 1.67) | 256 | 71.1% | +2.59% (`n = 163`, `t = +0.48`) | +7.70% (`n = 93`, `t = +1.14`) | +4.45% (`t = +1.05`) | +1.88% (63.0%, `n = 219`) |
| `G1` (<= 2.08) | 205 | 69.3% | +12.47% (`n = 172`, `t = +2.15`) | -9.33% (`n = 33`, `t = -0.75`) | +8.96% (`t = +1.70`) | +1.23% (59.1%, `n = 115`) |
| All | 461 | 70.3% | +7.66% (`n = 335`, `t = +1.92`) | +3.24% (`n = 126`, `t = +0.54`) | +6.45% (`t = +1.94`) | +1.65% (61.7%, `n = 334`) |

- **Dropping Spain and applying Shin de-margining worked directionally.** Removing `SP1` eliminated the family's chronic negative drag (`-2.1%` in the parent, `-2.6%` in `pinnacle-value`), and Shin de-margining on `Avg` opened up 461 qualifying favourite bets versus just 80 under basic proportional normalisation on `Avg` (where the `6.71%` mean overround is charged equally to favourites and longshots). Home (`338` bets, `+5.79%`, CLV `+1.52%`) and away (`123` bets, `+8.28%`, CLV `+2.07%`) favourites both contributed.
- **The edge decayed sharply after 2021.** Split by era, bets returned `+14.38%` in 2005–2011 (`n = 103`, `t = +1.92`), `+4.68%` in 2012–2017 (`n = 232`, `t = +1.00`, CLV `+1.93%`), and `+11.28%` in 2018–2021 (`n = 69`, `t = +1.54`, CLV `+2.25%`), before falling to `-6.49%` in 2022–2026 (`n = 57`, `t = -0.67`, CLV `-0.05%`, `42.1%` beat close). After 2017, Greece flipped negative (`-9.33%` over 33 bets, CLV `-0.18%`) while Italy stayed positive (`+7.70%` over 93 bets, CLV `+1.70%`), consistent with the post-2017 Greek slope shrinkage noted in `football-flb-calibration-southern-europe`.
- **Execution concentrates in soft European bookmakers.** Interwetten (`IW`, `202` bets, `+9.06%`, `t = +1.88`, CLV `+1.29%`), William Hill (`WH`, `73` bets, `+11.26%`, CLV `+2.46%`), Bet&Win (`BW`, `41` bets, `+13.12%`, CLV `+3.56%`), Ladbrokes (`LB`, `24` bets, `+16.75%`), and Bet365 (`B365`, `21` bets, `+13.86%`) drove the entire profit. Sharper or late-era books lost: `1XB` (`36` bets, `-12.58%`), `PS` (`27` bets, `-3.89%`, CLV `-0.97%`), and `VC` (`14` bets, `-33.50%`).
- **Pre-closing consensus cannot beat kickoff closing odds on proper scores.** Log score (`0.9479` vs `0.9415`) and Brier score (`0.5625` vs `0.5585`) lose to Shin closing odds, as expected when comparing Friday/Tuesday afternoon quotes to kickoff prices.

**Did the thesis hold?** Partially, but refuted on its formal gates. The economic claim held directionally — removing Spain and screening best bookmaker odds against Shin-de-margined consensus turned the family from negative ROI and negative CLV into `+6.45%` ROI, `+1.65%` CLV, and `+3.2%`/yr against bills' `+1.7%`/yr, staying positive after 2017 (`+3.24%` ROI). Yet the rule fires on only 15.8% of match dates (`0.19%` mean gross exposure, below the 1% gate), fails DSR (`0.709` over 4 trials) and StepM, relies heavily on slow recreational bookmakers (`IW` alone is 44% of bets), and lost both ROI (`-6.49%`) and CLV (`-0.05%`) in 2022–2026.

## What it did without

- **Full 40-bookmaker individual quotes.** `Avg` aggregates roughly 30–40 bookmakers (Betbrain then OddsPortal), whereas execution is restricted to the 7–14 individual bookmakers recorded in `football-data.co.uk`. Access to the full set of individual quotes (recorded under `wanted`) would generate more bets and narrower standard errors.
- **Executable exchange prices and account limits.** Nearly all profits came from soft European bookmakers (`IW`, `WH`, `BW`, `LB`, `B365`), which routinely restrict or close accounts that consistently beat the closing line (`docs/literature/beating-the-bookies.md`). Betfair historical exchange data with matched volume and commission is recorded under `wanted`.
- **Consistent consensus provider.** `Avg` switches from Betbrain (`BbAv`) through 2018/19 to OddsPortal (`Avg`) from 2019/20, and drops Pinnacle from July 2025.
- **Pre-closing timestamps.** Quotes lack exact timestamps, so simultaneous availability of the consensus average and the best individual bookmaker's price is assumed rather than verified.

## Literature issues

None opened. All cited sources are already covered in `docs/literature/`: Angelini and De Angelis (2019) in `docs/literature/football-betting-efficiency.md`, Štrumbelj (2014) and Shin (1991, 1993) in `docs/literature/shin-betting-odds.md`, Kaunitz, Zhong and Kreiner (2017) in `docs/literature/beating-the-bookies.md`, Snowberg and Wolfers (2010) in `docs/literature/favourite-longshot-bias.md`, and `football-data.co.uk` in `docs/literature/football-data.md`.
