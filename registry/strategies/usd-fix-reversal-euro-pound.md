# The dollar around the European fixes, in the two cheapest pairs

## The claim

The US dollar rises against the euro and the pound from the European open to the ECB fix, and falls from the London 4 p.m. fix to the end of the New York day. A rule that holds EURUSD and GBPUSD short (long the dollar) in the first window, long (short the dollar) in the second, and bills at other times, keeps more of that move after costs than `usd-european-fix-reversal` did, because each fill costs half as much.

## What failed before, and what this revision changes

It is a `revise` draw on hourly `fx`, a new trial in the family of `usd-european-fix-reversal` (#1217). That unit held USDCHF and USDCAD in the same two windows. It was rejected: Sharpe −5.72 and −16.9% a year from 2024 to 2026. The pattern before costs was positive but small, about 1 bp a day. The costs took about 9 bp a day: four fills a day at 2 bp of quoted spread each (costs were 499% of the Sharpe ratio before costs).

So the cost of each fill is what failed. This revision changes the pairs only, and keeps the hours that come from the paper:

- **EURUSD and GBPUSD quote 1 bp of spread**, against 2 bp for USDCHF and USDCAD (tastyfx, `registry/tickers/*.yaml`, #1175). The four fills a day then cost half as much.
- **They are the European currencies.** The paper finds the dollar's rise before the ECB fix strongest against the European currencies, and the Canadian dollar's "more muted". The euro is the currency of the ECB fix itself, and the pound is the currency of the London fix's home market.
- The yen also quotes 1 bp, but the paper finds it "the sole exception" after the London fix, so it stays out.

These pairs were not chosen on a result: no backtest of them in these windows has run.

## The mechanism

Krohn, Mueller and Whelan (2021) find a W-shaped intraday pattern in the dollar. Dealers buy dollars before the main benchmark fixes to hedge the fixing orders that customers place, such as index funds and corporates that trade at the fix rate. That buying pushes the dollar up before the fix. After the fix, dealers unload the inventory, and the dollar reverts. The paper's order-flow results support inventory risk as the cause: a pre-fix order imbalance is followed by a post-fix reversal of about 2.5 to 3.5 basis points. Those who lose to the rule are the customers who trade at the fix and pay for the dealers' inventory risk.

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48, October 2021. Its sample is "January 1999 until December 2019", so its sample end is 2019-12-31, as the parent's write-up records. The parent's write-up gives the windows and quotes used here; this run read no external page (an unattended run, #1528). Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- Issue #1740 already asks for a review of the paper, so no new literature issue is needed.

## What the dependency graph says

Nothing that bears on the rule. The graph (`registry/graphs/all.json`, built 2026-12-08) holds `EURUSD=X` and `GBPUSD=X`, but it is built from daily closes, so its edges give lags in days. The rule acts on the hour of the day, within one day, so it uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EURUSD` and `GBPUSD`, Yahoo Finance's hourly bars. Both quote the foreign currency in dollars, so a long position is short the dollar.
- Horizon: hourly.
- Gate, as in the parent: `(clock(Europe/Berlin) >= $pre_start and clock(Europe/Berlin) < $pre_end) or (clock(Europe/London) >= $post_start and clock(Europe/London) < $post_end)`, with `pre_start: 7`, `pre_end: 13`, `post_start: 15`, `post_end: 21`. A rule acts at a bar's start and fills at its close, so the first window holds from 08:00 to 14:00 Frankfurt time, and the second from 16:00 to 22:00 London time.
- Score: `difference(clock(Europe/Berlin), $mid)`, with `mid: 14`: the parent's score with its sign turned, because these pairs have the dollar as the quote currency. It is below 0 in the first window (short the pairs, long the dollar) and above 0 in the second (long the pairs, short the dollar).
- Sizing: equal shares, `side: sign`, half the book in each pair in the windows, else bills.
- Benchmark: cash (three-month bills).
- Costs: the pairs' quoted spreads, 1 bp each, and their carry (`fxcarry`).

## The result expected, and what refutes it

Expected: a return before costs near the parent's, about 1 bp a day, perhaps more if the euro and the pound move more around the European fixes than the franc and the Canadian dollar. The costs fall to about 4.5 bp a day. So the net return is still most likely below bills, but by less than the parent.

Refuted: a return before costs that is not positive, which says the dollar didn't rise before the ECB fix and fall after the London fix against the euro and the pound over this sample. A net return that is still below bills refutes the rule as a trade at these spreads, even if the pattern holds before costs.
