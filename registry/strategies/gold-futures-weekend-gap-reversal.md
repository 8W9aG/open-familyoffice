# Fade a large weekend gap in micro gold futures

## The claim

When COMEX micro gold futures (`MGC`) open after the weekend more than 0.4% away from their Friday close, they move back toward the Friday close over the next day. A rule that holds `MGC` against such a gap for the first 24 hourly bars of the week, and bills at other times, earns more than bills after costs over Yahoo's hourly sample.

## The mechanism

CME Globex shuts gold from Friday 17:00 to Sunday 18:00 New York time, but news still comes in, and gold is the asset that people buy on news of war or crisis. At the Sunday open, Asia's day has not begun, few traders quote, and the book is thin. Orders that built up over the weekend, such as stop orders and hedges after the news, meet that thin book, so the first price can overshoot the news. When Tokyo, Shanghai and then London trade, the market has depth again, and liquidity providers take the other side of the overshoot. The rule takes the side of these liquidity providers. Those who lose to it are the traders who must trade at the open and pay for immediacy in a thin market.

This is the mechanism of Dao, McGroarty and Urquhart (2016) for spot FX, put on a second market. The registry's FX unit on it, `fx-weekend-gap-reversal`, was rejected: the large gaps reversed by about a fifth in the first day, and the two fills of each trade cost about as much. Gold differs in two ways that could help. Its weekend news is larger, because it is a haven, and `MGC` has a quoted spread of 1 bp (`registry/tickers/MGC.yaml`), so each trade costs less, as a part of the gap, than in the pairs with 2 or 3 bp. The rule is the same rule on a new market, so it is a trial in the family of `fx-weekend-gap-reversal`, and the family's deflated Sharpe ratio counts both.

This is an `explore` draw on hourly `futures`. The draw suggests `MGC`. No unit trades a weekend gap in a future. The earlier hourly gold units trade times of day (`precious-metals-overnight-*`) and FOMC days (`metals-pre-fomc-gold`, `metals-post-fomc-drift`, `gold-fomc-statement`).

## The sources

- Dao, T. M., McGroarty, F. and Urquhart, A. (2016). A calendar effect: Weekend overreaction (and subsequent reversal) in spot FX rates. *Journal of Multinational Financial Management* 37–38, 158–167. <https://doi.org/10.1016/j.mulfin.2016.11.001>. The paper is about spot FX, not gold. Its abstract states the publication year, 2016, but not its sample end, so the spec gives `published: 2016` and no sample end. Issue #2482 asks for its review. No page in `docs/literature/` covers it, and this unattended run reads no external page.

## The dependency graph

The draw suggests daily edges into `MGC=F` from FRED's `DGS5` and `DGS3`, at a lag of 3 days with a negative sign. No ticker report in `docs/tickers/` covers `MGC` or `GC`. The rule reads only `MGC`'s own hourly bars across the weekend, so it uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Ticker: `MGC`, from Yahoo Finance's continuous front-month series `MGC=F`. Its hourly bars stop on Friday afternoon New York time and start again on Sunday evening.
- Horizon: hourly.
- The gap: `gap(hours, hold)` with `hours: 24`, so the break is the weekend or a holiday. Its value is the log change from the last close before the break to the close of the first bar after it, for the first `hold` bars after the break.
- Gate: `gap(hours, hold) > $big or gap(hours, hold) < $small`, with `big: 0.004` and `small: -0.004`. Gold's daily volatility is about twice that of a major currency pair, so the FX unit's 0.2% is doubled. The level was chosen before the test and isn't tuned.
- Score: `difference($zero, gap(hours, hold))`, with `zero: 0`. With `side: sign`, a gap up is held short and a gap down is held long.
- Hold: `hold: 24` bars, as in the FX unit: about the Asian, London and New York sessions of Monday.
- Sizing: all of the book in `MGC` while the gate holds, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short in turn, and out of the market most of the week.
- Costs: `MGC`'s quoted spread of 1 bp and the futures fee per contract.

A roll of Yahoo's continuous series on a weekend would show as a false gap. Yahoo doesn't state the day of the roll (#464), so the test can't remove it.

## The result expected, and what refutes it

Expected: a positive return before costs, of a part of the gap. Each trade makes two fills, at about 1 bp of spread each, against a gap of at least 40 bp, so if a fifth of the gap reverses, the net return is positive. Yahoo keeps about two years of hourly bars, so the sample has about 100 weekends, and gold gaps by more than 0.4% on only some of them. So the verdict is likely `inconclusive` or `rejected` on the deflated Sharpe ratio, whatever the sign.

Refuted: a return before costs that is not positive, which says that large weekend gaps in gold didn't reverse in the first day over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.
