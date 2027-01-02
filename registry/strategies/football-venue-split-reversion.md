# Fade extreme home-away goal-difference splits updated each quarter

Draw `draw-0102021152`: an explore draw for a quarterly strategy in sports betting, using the draw's five suggested football divisions (`B1`, `F1`, `SC2`, `SC3`, `EC`). I commit this thesis before any test.

## The claim

In European league football (`B1`, `F1`, `SC2`, `SC3`, `EC`), a club's trailing home-versus-away goal-difference split beyond the division's average home-field advantage is mostly sampling noise rather than a persistent venue skill. Updating team splits once per calendar quarter from the trailing 365 days and backing the side whose venue split is unfavoured by at least `0.75` goals per match combined (`excess(Home) + excess(Away)` of at least `+0.75` for Away, or at most `-0.75` for Home) earns positive return on investment, positive closing line value, and a positive net Sharpe ratio over cash at the best named-bookmaker pre-match price.

## The mechanism

- **Venue splits are noise, not persistent team skill.** Heuer and Rubner (2009) show in Bundesliga data that team-specific deviations from the league's average home-field advantage have virtually zero persistence compared to overall team strength. Over ~10 to 19 home and away matches in a trailing year, an extreme gap between a club's home goal difference and its away goal difference is mostly small-sample noise.
- **Bettors anchor on separate home and away tables.** League tables, form guides, and punditry prominently split each club's record into "home form" and "away form", labelling clubs as "home fortresses" or "poor travellers". When a "home fortress" (`excess > 0`) hosts a "poor traveller" (`excess > 0`), recreational money shades the price toward the home team, leaving the away team underpriced. Symmetrically, when a "poor home side" (`excess < 0`) hosts a "road warrior" (`excess < 0`), recreational money shades the price toward the away team, leaving the home team underpriced.
- **Lower-liquidity divisions amplify bookmaker and bettor anchoring.** Four of the five suggested divisions (`B1`, `SC2`, `SC3`, `EC`, alongside `F1`) sit outside Europe's highest-liquidity betting markets, where bookmakers carry wider margins and shade opening lines more heavily to recreational narratives.
- **Who is on the other side.** Recreational bettors who extrapolate separate home and away league tables instead of regressing venue splits toward the division's mean home-field advantage.

Against it:

- **Sharp bookmakers already price overall team strength plus a league-level home advantage.** Even if recreational bettors anchor on home/away splits, Pinnacle and major European books use Poisson or Dixon–Coles models that shrink team-specific home advantage toward the league mean, so the best named-bookmaker pre-match price may already strip out the noise.
- **Real venue effects exist at the margin.** Artificial turf pitches (present in Scottish lower leagues and occasionally in Belgium or France), long travel distances, or unusual stadium conditions can create genuine, persistent team-specific home advantages. Fading those clubs would bet against real edge.
- **Overround drag.** Even a real 1% to 2% pricing error can be wiped out by the bookmaker margin in `SC2`, `SC3`, and `EC` (typically 4% to 7% at individual books).

## The sources

- **Heuer, A. and Rubner, O. (2009).** Fitness, chance, and myths: an objective view on soccer results. *European Physical Journal B* 67(3), pp. 445–458. Sample covers Bundesliga seasons through 2007/08 (`sample_end: 2008`, `published: 2009`; tracked in literature issue `#1596`). Supplies the core empirical finding that team-specific home-advantage deviations from the league mean are largely random noise.
- **Walsh, C. and Joshi, A. (2024).** Machine learning for sports betting: should model selection be based on accuracy or calibration? Reviewed in `docs/literature/calibration-sports-betting.md` (evaluation framework).

I have not looked at any backtest return, ROI, or CLV of this signal on `B1`, `F1`, `SC2`, `SC3`, or `EC` before committing this thesis.

## What the dependency graph says

`B1`, `F1`, `SC2`, `SC3`, and `EC` are match tables rather than price series; none has a ticker report in `docs/tickers/` or any edge in `registry/graphs/all.json`. This thesis uses no dependency-graph edge.

## The exact rule

- **Tickers:** `B1` (Belgian Pro League), `F1` (French Ligue 1), `SC2` (Scottish League One), `SC3` (Scottish League Two), and `EC` (English National League).
- **Benchmark:** `cash` (three-month Treasury bills).
- **Horizon and update cadence:** `quarterly`. On the first match date of each calendar quarter (`4 * year + (month - 1) // 3`), before that date's fixtures, compute each division's venue-split table from completed matches in `history` played within the trailing `window: 365` calendar days (`played >= first_date - 365 days`). The table stays fixed for the entire quarter.
- **Venue-split formula (per division):**
  - Division mean home-field advantage: `hfa = mean(home_goals - away_goals)` across all completed matches in that division in the trailing 365 days.
  - Qualifying teams: teams with at least `min_venue_matches: 8` home matches and at least `8` away matches in that division in the trailing 365 days.
  - For each qualifying team `T`, compute its mean home goal difference `gd_home(T)` and mean away goal difference `gd_away(T)`. Its excess home-vs-away split is:
    `excess(T) = 0.5 * (gd_home(T) - gd_away(T)) - hfa`.
- **Betting rule:** For each match `Home vs Away` in the quarter where both teams are in the division's quarterly table:
  - Let `gap = excess(Home) + excess(Away)`.
  - If `gap >= min_gap` (`0.75` goals/match): bet `1` unit (`unit_stake: 0.01`, 1% of bankroll) on `AWAY` to win.
  - If `gap <= -min_gap` (`-0.75` goals/match): bet `1` unit (`0.01`) on `HOME` to win.
  - Otherwise: place no bet.
- **Price and forecast:** Best pre-match decimal odds among the individual named bookmakers (`BOOKS`, excluding `Avg`, `Max`, and Betfair Exchange), with the consensus probability forecast taken from the mean inverse odds across those same bookmakers (`priced`).
- **Parameters:** `window: 365`, `min_venue_matches: 8`, `min_gap: 0.75`, `unit_stake: 0.01`. None is tuned; this draw tests this single parameter set.

## The result expected, and what refutes it

**Expected:** several hundred to a few thousand qualifying bets across the five divisions from 2005 to 2026; if bettor anchoring on home/away tables survives the bookmaker overround, positive ROI (roughly `+1%` to `+4%`), positive mean closing line value against Pinnacle's closing prices, and a net Sharpe ratio above cash. More realistically, given bookmaker margins in lower divisions, ROI may be slightly negative or near zero even if mean CLV is mildly positive.

**Refuted if any of these holds:**

- Net ROI across all bets is `0%` or below, or fails to beat the price-matched random-bet null (`betting benchmarks` fails).
- Mean closing line value against Pinnacle's closing prices is `0%` or below (`closing line value` fails).
- The deflated Sharpe ratio fails to reach `0.95`, or the post-2008 `after the source` window (`sample_end: 2008`) has non-positive excess return.
