# Lean hogs against live cattle from a stretch of their ratio to its return to the mean, hourly

Draw `draw-1226104743`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `CT` and `HO`. This unit uses `HE` from that list and adds `LE`, which trades on the same exchange in the same hours. This thesis is committed before any test.

## The claim

When the price of lean hog futures (`HE`) moves far from its recent level against live cattle futures (`LE`), it comes back within weeks. So a pair that holds the cheap one long and the dear one short, from the stretch to the return to the mean, earns more than bills after costs.

## The mechanism

Pork and beef are substitutes for a shopper, a retailer and a restaurant. When one grows dear against the other, some demand moves to the cheap one, and that pulls the ratio back. The same funds trade both futures, so a rush into one of them can also push the ratio past what supply explains. The losers are the traders who pay for speed in one market during such a rush, and the pair is paid for taking the other side.

The mechanism is weak on this horizon. The herds of hogs and cattle move on cycles of different lengths, so a stretch can be news about supply that doesn't reverse. Each front contract also has its own season. No source in this repo tests the pair, and the substitution argument is reasoning, not a finding.

## The sources

- Gatev, Goetzmann and Rouwenhorst (2006), `docs/literature/pairs-trading.md`: open a pair at two standard deviations and close it when the prices cross again. The repo's page read the working paper, whose sample ends in 1997. The journal version was published in 2006. They traded stocks, not futures, and they chose pairs by past closeness, which this unit doesn't do.
- `gold-silver-ratio-hourly-close-at-mean` (this registry): the same rule on GLD and SLV. It was rejected, with a Sharpe ratio of −0.69 over 20 years. So the prior for this rule is poor. Metals are one trade on the dollar and rates, and meats are not, so this is a separate family.
- `crack-spread-fade-ho-cl-daily` (this registry): a fade of another commodity spread, also rejected. This is a second reason for a poor prior.
- `docs/tickers/HE.md` (`data_through: 2026-12-22`): it gives the faults of the data, the roll jumps and the thin front month before an expiry. It doesn't suggest this rule. Its section 4 finds that hogs' daily returns continue at a lag of one day (0.087), which works against a fast fade. I read it before writing this thesis.

No new source was read. This run is unattended, so it read no external page.

## What the dependency graph says

`docs/tickers/HE.md` says that the latest build has no usable edge for `HE`. `LE` has no report. `registry/graphs/suggested-edges.json` has no edge for either. The rule uses no edge.

## The exact rule

- **Tickers:** `HE` and `LE`. Each hour, read the z-score of `HE`/`LE` over the last 120 hourly bars. The day session has about five or six bars, so this is about four to five weeks.
- **Open:** when the z-score is more than 2 from 0, hold the cheap future long and the dear one short, each half of the book.
- **Close:** when the z-score is back at 0, or when 120 bars pass with no new stretch. Otherwise hold bills.
- **One expression** gives the legs opposite signs. On `HE` it reads 1 − `HE`/`LE`, and on `LE` it reads `HE`/`LE` − 1.
- **Buffer:** 0.10 of a held weight, so that drift alone doesn't trade each hour.
- **Parameters:** `window: 120`, `open: 2`, `close: 0`, `hold: 120`, `buffer: 0.10`. The lines are the source's, and the window follows `gold-silver-ratio-hourly-close-at-mean`'s four weeks. None was tuned. This is the first trial of a new family.
- **Benchmark:** bills (`DTB3`), because the pair holds no net exposure.
- **Costs:** the harness's, with each future's spread estimated from hourly ranges (#1175).

## The result expected, and what refutes it

- **Expected:** 10 to 20 pairs a year, a mean return above 0 before costs, and a small net Sharpe ratio.
- **Refuted** if the net Sharpe ratio is not above 0, or if the pairs earn nothing on average before costs.
- Yahoo keeps about 730 days of hourly bars, too few to pass the deflated Sharpe ratio (#1360). So a pass of the other checks would be a reason to get longer data, not a result.
