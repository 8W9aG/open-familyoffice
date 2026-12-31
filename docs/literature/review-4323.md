# Anyone for Tennis (Betting)?

## Citation

David Forrest and Ian McHale, University of Salford, European Journal of Finance 13(8), 1 December 2007. [Anyone for Tennis (Betting)?](https://www.researchgate.net/publication/24080578_Anyone_for_Tennis_Betting).

## Status

**Not applicable.** The historical bins give no reliable profitable entry.

## Read

On 2026-12-31, AI read the authors’ text, bookmaker list and return tables through a research assistant. I could not establish a retirement convention or a match-length breakdown.

## Summary

**Claim.** Favourites lose less than longshots in men’s tennis betting.

**Method.** The authors compare decimal odds and realised returns from eight bookmakers for over 8,500 singles matches from June 2002 through August 2005. The regressions randomly select one player per match.

| Setting | Finding |
| --- | --- |
| Bet365, 16,460 bets | Mean return −10.2% at quoted odds |
| 7,902 matched favourites and their opponents | −3.9% versus −16.6% |
| Implied probability 0.75–0.80 | +0.2% over 1,189 bets, t = 0.119 |

## Where the claims go beyond the evidence

**Limits.** A positive subdivision among many negative bins gives little evidence of profits. Bet365’s average book sums to about 1.075. The paper does not establish the effect at Pinnacle’s close.

## Use in this repo

**Application.** `docs/tickers/ATP.md` reports near zero on five-set favourites and −2.2% on three-set favourites. Use `registry/datasets/tennis-data.yaml` to match odds bins within format and tournament. Report retirement voids separately from official losses. The four-win fatigue rule in `atp-deep-run-fade` needs its own control.
