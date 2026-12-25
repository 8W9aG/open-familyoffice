# Buy-writing on the S&P 500, out only while a VIX far above its own quarter's mean gets worse

Draw `draw-1225052014`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-easing`, and it is the fifth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## The claim

Each day, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold each month). Leave it for three-month Treasury bills only while two things are true. The VIX is at least 1.25 times its own mean of the last 63 trading days, and the VIX is higher than it was five trading days before. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held. It does so from 1990 to November 2007 too, a span that no trial of this family has seen.

## What failed in the unit that it revises

`put-write-vix-curve-easing` leaves while the VIX is at or above Cboe's three-month index and is rising. Its write-up and those of its two later revisions name one failure that no change of the lines can repair:

- **Two crashes carry the result.** Without the exits of October 2008 and of February and March 2020, the parent's Sharpe ratio falls below that of `CBOE-PUT` held.
- **The sample can't be made longer.** The three-month index starts on FRED in December 2007, and `CBOE-PUT` starts in January 2007.
- **More trials don't help.** The fourth trial says that a fifth change of the lines "would fit the same two crashes again".

So this revision keeps the parent's idea and changes the sample. It takes a gauge of stress and an option index that both go back to 1990. The added years hold the stress of 1990, 1997, 1998, 2001 and 2002, and the summer of 2007.

## The mechanism

**The gauge.** The VIX returns to its normal level after a shock. So the three-month index sits between the VIX and that level, and the curve inverts when the VIX is far above normal. The VIX's own mean over a quarter is a measure of that level which needs no second index.

**The option.** By put-call parity, a stock held with a call sold on it equals bills with a put sold at the same strike. A 30-delta call is above the market, so `CBOE-BXMD` equals bills with a put sold that is in the money. It earns the same kind of premium as `CBOE-PUT`, and it carries more of the stock market's risk.

**Why it should pay.** While fear grows, stocks fall and options gain value, so the seller loses on both. Once the VIX falls, the seller earns a rich premium and any rebound. The buyers of protection pay for that. The sellers who must stay invested carry the loss of the first phase.

The case against it is strong. The first phase is short, and the signal is two sessions old when the rule trades. The bear market of 2000 to 2002 was slow, and the VIX rose with little warning and fell again many times. The rule can then sell after each fall and buy after each rebound. With more stock risk in the index, a missed rebound costs more than it did for the parent.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It reports that a wide gap between implied and realised variance comes before higher stock returns. That supports a return to the market after the peak. It does not test this rule.
- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. Its review is `docs/literature/volatility-managed-portfolios.md`. It reports that recent volatility predicts the next month's volatility and barely predicts the return, so less risk after a rise in volatility raises the Sharpe ratio. It tests no options and no VIX.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** The rule's form comes from trials on the data after December 2007, so a good result there is no new evidence. The span before it is new to this family. It is not new to me: I know that stocks fell in 1990, 1998, and 2000 to 2002, and when. Other units of this registry have tested `CBOE-BXMD` on it with other signals. I have computed no return of any ticker for this rule.

## How the level of 1.25 was set

I chose it from the two volatility series only, before the claim, with no price of any ticker. From December 2007 to December 2026 the curve was inverted on 10.2% of days. The VIX was at or above 1.268 times its 63-day mean on the same share of days, and 69% of those days had an inverted curve. I rounded 1.268 to 1.25. I also looked at means of 21, 126 and 252 days, whose matching levels were 1.18, 1.32 and 1.39. I took 63 days because it is the three months of the index that it replaces, and because it agreed with the inverted curve most often, by a small margin. I looked at levels of 1.15, 1.2 and 1.3 with 63 days too, only for the share of days and the number of exits.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no edge. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held.
- Rebalance: daily, on daily bars.
- Condition: hold 100% in `CBOE-BXMD` when FRED's `VIXCLS` divided by its mean over `quarter` trading days is below `level`, or when the change in `VIXCLS` over `lookback` trading days is zero or less. Hold three-month Treasury bills otherwise.
- Timing: the harness reads the series only from the time that FRED posts it, and estimates that time for years before FRED's archive.
- Parameters: `quarter: 63` and `level: 1.25`, as set above. `lookback: 5` and `zero: 0` are the parent's. This draw will try no other value.

## The result expected, and what refutes it

Expected: out on about 5% of days before December 2007 and 9% after it, with 200 to 230 exits in all. Most exits will be short, as the parent's were. I expect a smaller drawdown than the benchmark's and a small gain in the Sharpe ratio. With so few days out, the excess return over the benchmark will probably not pass its check.

The span from 1990 to 30 November 2007 is the main test. I will compute it from the record's daily returns. Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXMD` held, over the whole sample.
- The same is true from 1990 to 30 November 2007.
- `CBOE-BXMD` earns more a year over bills on the days out than on the days in, from 1990 to 30 November 2007.
- The rule does no better than `CBOE-BXMD` held at random times with the same exposure over the whole sample: a percentile at or below 50.
