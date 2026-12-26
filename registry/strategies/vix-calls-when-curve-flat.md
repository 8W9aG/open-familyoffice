# Buy VIX calls on stocks only while the VIX curve is flat

Draw `draw-1226132358`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## The claim

Always hold the S&P 500, and add VIX calls only while they are cheap for what they cover. At the start of each month, read the VIX as a share of the three-month index. While that share is above its own one-year median, the curve is flat or inverted, and the rule holds `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise the curve is steep, and the rule holds `SPY` with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

A VIX call is priced from the VIX future, not from the VIX itself.

- **A steep curve makes the call dear.** The future then stands far above the VIX, and it falls towards the VIX as it nears expiry. The buyer of the call pays for that fall each month, even when the VIX does not move.
- **A flat curve makes it cheap.** The future stands near the VIX or below it, so the buyer pays little or nothing for the roll down.
- **The premium moves the wrong way.** By Cheng (2019), the premium in VIX futures falls or stays flat when risk rises. If so, insurance is cheapest as the danger grows.
- **Who loses.** The seller of the calls does, when it asks too little as risk rises. Cheng links the fall in the premium to a fall in the demand for hedges. In a steep curve, the loser is the hedger who buys all the time, and the rule declines to be that buyer.

**The case against the rule.**

- A flat curve often comes after the VIX has risen. The VIX tends to fall back, and the calls then expire with no value.
- A crash from a calm market starts with a steep curve, and the rule then holds no calls.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. Many months with a steep curve are such months, so there the two holdings are almost the same, and the switch can save little.
- The index buys its calls at the VIX expiry in the middle of the month. The rule switches at the start of a month, so it buys into calls about two weeks old.

## The sources

- **Cheng, I.-H. (2019).** The VIX Premium. *Review of Financial Studies* 32(1), pp. 180–227. It has no review in `docs/literature/`. This was an unattended run with no web access, so I cite its main finding from memory and have not read it for this draw. I give its year of publication and no sample end. It studies VIX futures. The step to VIX calls, to this measure of the curve and to this rule is my own.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the cost of insurance on S&P 500 volatility on average.

**Related units.** The family of `put-write-vix-curve` reads the same two indices, each day, to leave a put-writing position when the curve inverts. `put-write-with-vix-calls` holds `CBOE-VXTH` with no signal. `option-side-policy-uncertainty` chose between `CBOE-VXTH` and a covered call by the news. None chooses when to add VIX calls to stocks.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020, and that the write-up of `put-write-with-vix-calls` puts almost all the gain of `CBOE-VXTH` over `SPY` in those two years.
- I know that the VIX had risen by the end of January 2020, so the rule may well hold the calls into that crash. I have not computed the signal on any date.
- I have not computed any return of this switch before this commit.

## What the dependency graph says

`SPY` and `CBOE-VXTH` have no report in `docs/tickers/`, and the draw suggested no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** monthly, on daily bars. The harness reads the values known by the day it acts, and fills at that day's close.
- **Signal:** FRED's `VIXCLS` ÷ `VXVCLS`, read on the ticker's own bars, so that both have the same date.
- **Rule:** when the newest value is above the median of the last 252 bars, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `window: 252`, the usual year. The median splits the months in about two halves with no level to tune. This draw will try no other value.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

`VXVCLS` starts in December 2007, so the test starts about a year later, near the end of 2008. It misses October 2008.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` in 40% to 55% of months, about five switches a year, and a Sharpe ratio 0 to 0.15 above that of `SPY`. March 2020 will probably decide the sign. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.
- That last gap is no longer above zero when March 2020 is left out. Then one month, and not the curve, makes the result.
