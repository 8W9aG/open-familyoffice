# The dollar before the ECB fix and after the London fix

## The claim

The US dollar rises against the Swiss franc and the Canadian dollar from the European open to the ECB fix, and falls from the London 4 p.m. fix to the end of the New York day. A rule that holds USDCHF and USDCAD long in the first window, short in the second window, and bills at other times, earns a positive return before costs over Yahoo's hourly sample.

## The mechanism

Krohn, Mueller and Whelan (2021) find a W-shaped intraday pattern in the dollar. Dealers buy dollars before the main benchmark fixes to hedge the fixing orders that customers place, such as index funds and corporates that trade at the fix rate. That buying pushes the dollar up before the fix. After the fix, dealers unload the inventory, and the dollar reverts. The paper's order-flow results support inventory risk as the cause: a pre-fix order imbalance is followed by a post-fix reversal of about 2.5 to 3.5 basis points. Those who lose to the rule are the customers who trade at the fix and pay for the dealers' inventory risk.

It is an `explore` draw on hourly `fx`. No hourly strategy holds USDCHF or USDCAD yet. The earlier hourly FX units (`eurusd-us-hours`, `aud-nzd-sydney-hours-short`) test Breedon and Ranaldo's local-hours pattern, not the fixes.

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48, October 2021. <https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/>. Its PDF was read for the rule and the dates. It states: "we construct intraday returns for the G9 currencies for the sample period from January 1999 until December 2019", so its sample end is 2019-12-31. It also appears in the *Journal of Finance* (2024), but that page returned 403, so its date isn't given here. The spec gives the sample end, and the harness splits the backtest there. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- Its windows, in New York time: pre-ECB fix "2:00 a.m. to 8:15 a.m.", and post-London fix "11:00 a.m. to 5:00 p.m.". It states that "As European markets open, the dollar portfolio again depreciates by 4.2% per annum until the ECB fix, just to reverse its course again and to appreciate by around 4.6% from the London fix until the end of the trading day in New York" (the dollar portfolio holds the foreign currencies, so its fall is the dollar's rise). The yen "is the sole exception" after the London fix, and trading the yen around the European fixes lost about 6% over 1999–2019. So the rule leaves the yen out.

## The exact rule

- Tickers: `USDCHF` and `USDCAD`, Yahoo Finance's hourly bars. Both have the dollar as the base currency, so a long position is long the dollar. They are the draw's first two suggestions. The franc is a European currency, where the pre-ECB move is strongest. The Canadian dollar's pre-ECB move is "more muted" in the paper, and it is kept as the paper's G9 portfolio holds it, not chosen on the result.
- Horizon: hourly.
- Gate: `(clock(Europe/Berlin) >= $pre_start and clock(Europe/Berlin) < $pre_end) or (clock(Europe/London) >= $post_start and clock(Europe/London) < $post_end)`, with `pre_start: 7`, `pre_end: 13`, `post_start: 15`, `post_end: 21`. A rule acts at a bar's start and fills at its close (`registry/README.md`, *When a rule acts*). So the first window holds from 08:00 to 14:00 Frankfurt time, the European open to just before the ECB fix at 14:15. The second holds from 16:00 to 22:00 London time, the London fix to the New York close at 17:00 ET. Hourly bars can't hold to 14:15, so the first window ends at 14:00. On the few weeks a year when US and European daylight saving differ, 22:00 London is 16:00 or 18:00 ET. The hours come from the paper and were not tuned.
- Score: `difference($mid, clock(Europe/Berlin))`, with `mid: 14`. It is above 0 on the first window's bars (07:00 to 12:00 Berlin) and below 0 on the second window's bars (16:00 to 21:00 Berlin). With `side: sign`, each pair is held long in the first window and short in the second.
- Sizing: equal shares, half the book in each pair in the windows, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short the dollar in turn.
- Costs: the tickers' quoted spreads, 2 bp each (tastyfx, #1175), and the pairs' carry (`fxcarry`).

Yahoo keeps hourly FX bars for about two to three years, so the sample is short.

## The result expected, and what refutes it

Expected: a positive return before costs, of the order of the paper's 2.5 bp a window, so about 5 bp a day for the dollar basket over both windows, smaller in 2024–2026 if the pattern has decayed. The rule makes four fills a day, at 2 bp of spread each, so costs take several basis points a day, and the net return is likely near zero or below.

Refuted: a return before costs that is not positive, which says the dollar didn't rise before the ECB fix and fall after the London fix over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.
