# Back Italy and Greece favourites when the best bookmaker beats Shin consensus odds

Draw `draw-1207165643`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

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
2. **Wisdom-of-crowds consensus with Shin de-margining.** Across 30 to 40 bookmakers, the pre-match average price (`Avg`) aggregates information better than any single recreational book (Kaunitz, Zhong and Kreiner 2017). Converting `Avg` via Shin's model (`open_familyoffice.odds.probabilities`; Štrumbelj 2014) yields sharper favourite probabilities than basic normalisation because it assigns the booksum margin disproportionately to longshots. When an individual bookmaker posts a slower or shaded favourite price above that Shin fair price, the bettor captures positive expected value at that bookmaker's expense.

The ones who lose are slow or promotional individual bookmakers posting stale favourite prices above consensus, alongside recreational longshot bettors funding the asymmetric margin. The main risk to the claim is that `Avg` is a pre-closing average rather than a closing sharp price, that margins compressed after 2017 (reducing opportunities), and that outlier quotes can reflect stale or voidable prices or lead soft bookmakers to limit winning accounts.

## The sources

- **Angelini, G. and De Angelis, L. (2019),** "Efficiency of online football betting markets", *International Journal of Forecasting* 35(2), pp. 712–721 (`docs/literature/football-betting-efficiency.md`). Sample end: February 2017 (`2017`). Published: `2019`. Supplies the two statistically significant leagues with profitable best-odds ranges: Italy (`beta` significant at `p = 0.017`, odds `<= 1.67`) and Greece (`p = 0.003`, odds `<= 2.08`). The backtest is split at `2017`.
- **Štrumbelj, E. (2014),** "On determining probability forecasts from betting odds", *International Journal of Forecasting* 30(4), pp. 934–943 (`docs/literature/shin-betting-odds.md`). Sample end: 2011/12 (`2012`); published `2014`. Shows Shin's (1993) inversion outperforms basic normalisation across bookmakers and football leagues, and motivates `open_familyoffice.odds.probabilities`.
- **Kaunitz, L., Zhong, S. and Kreiner, J. (2017),** "Beating the bookies with their own numbers — and how the online sports betting market is rigged", arXiv:1710.02824 (`docs/literature/beating-the-bookies.md`). Sample end: 2016; published 2017. Uses the bookmakers' average price (`Avg`) as the fair-value consensus to identify outlier quotes.
- **football-data.co.uk** (`docs/literature/football-data.md`): `BbAv` (2005/06–2018/19) and `Avg` (2019/20 onward) are normalised to `Avg.pre.{H,D,A}` in `open_familyoffice/football.py`. Pinnacle (`PS`) odds became systematically out of date on 23 July 2025.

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
