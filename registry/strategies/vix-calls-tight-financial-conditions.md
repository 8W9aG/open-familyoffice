# Buy VIX calls on stocks only while financial conditions are tight

Draw `draw-1227115148`: an explore draw for a weekly strategy in the options market. I commit this thesis before any test.

## The claim

Always hold the S&P 500, and add VIX calls only while financial conditions are tight for their recent past. At the start of each week, read the Chicago Fed's National Financial Conditions Index (NFCI). While its newest value is above its mean of the last 52 weekly values, hold `CBOE-VXTH`: the S&P 500 with 0% to 1% of its value spent each month on VIX calls. Otherwise hold `SPY`, with no calls. This earns a higher net Sharpe ratio than `SPY`, and than `CBOE-VXTH` held all the time.

## The mechanism

- **Tight conditions lengthen the bad tail, not the good one.** The NFCI is a weighted mean of about a hundred measures of risk, credit and leverage. Adrian, Boyarchenko and Giannone (2019) find that when it is tight, the lower quantiles of future growth in gross domestic product (GDP) fall, while the upper ones hardly move. A tail option pays only in the bad tail. So it should be worth most in the state that lengthens that tail.
- **Tight conditions last.** Losses make lenders cut credit, which forces sales and makes more losses. This takes weeks or months, so a weekly signal can act on it.
- **Who loses.** The seller of the calls does, if it prices them from recent volatility and not from the state of credit. In loose conditions the loser is the hedger who buys all the time, and the rule declines to be that buyer.

**The case against the rule.**

- The NFCI is public, and the VIX is one of its inputs. The price of a VIX call may hold all of its news.
- The paper is about growth in GDP over the next quarter and year. It is not about stocks, volatility or the price of an option.
- The NFCI rises after markets fall. The VIX tends to fall back after a rise, and calls bought then expire with no value.
- A crash from a calm market gives no warning. The rule then holds no calls on its first days.
- `CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50. So it already leaves out some of the calm months, and the rule can save less there.
- The index buys its calls once a month. A weekly switch often buys calls that are one to three weeks old.

## The sources

- **Adrian, T., Boyarchenko, N. and Giannone, D. (2019).** Vulnerable Growth. *American Economic Review* 109(4). It has no review in `docs/literature/` yet, and issue #2988 asks for one. This was an unattended run with no web access, so I cite its main finding from memory and have not read it for this draw. I give its year of publication and no sample end. The steps to VIX calls, to the 52-week mean and to this rule are my own.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the cost of insurance on S&P 500 volatility on average.

**Related units.** `vix-calls-when-curve-flat` switches between the same two holdings each month by the VIX curve. Its thesis was refuted. This unit reads credit and funding, not the VIX curve, and rests on another source, so it starts its own family. `option-side-credit-spread` and `jobless-claims-option-side-weekly` choose between bought puts and sold calls. `hyg-financial-conditions-easing` and `commodity-etfs-financial-conditions` leave their assets for bills when the NFCI rises over 4 weeks. Both were rejected. No unit times VIX calls by the NFCI.

**Hindsight.** No span is clean.

- I know that VIX calls paid in October 2008 and in March 2020. The write-up of `vix-calls-when-curve-flat` shows that March 2020 alone carried that rule.
- I know that conditions were tight from the second half of 2007 and loose in February 2020. So I expect the rule to hold the calls through 2008, and to come late to the crash of 2020. I have not computed the signal on any date.
- I have not computed any return of this switch before this commit.

## What the dependency graph says

`SPY`, `CBOE-VXTH` and `NFCI` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 name neither `CBOE-VXTH` nor `NFCI`. The thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-VXTH` and `SPY`. Benchmark: `SPY` bought and held.
- **Rebalance:** weekly, on daily bars.
- **Signal:** FRED's `NFCI`, as known at each decision. The Chicago Fed posts each week's value in the week after it.
- **Rule:** when the newest value is above the mean of the last 52 weekly values, hold 100% `CBOE-VXTH`. Otherwise hold 100% `SPY`.
- **Parameters:** `weeks: 52`, a year of values. The mean needs no level to tune. This draw will try no other value.
- **Costs:** the registry's spread and roll cost of the index, and the spread of `SPY`.

`CBOE-VXTH` starts on 2006-03-31, so the test holds both 2008 and 2020. The Chicago Fed revises the whole NFCI each week. ALFRED has no vintages of it from before 2011. So before then the rule reads revised values that no trader had.

## The result expected, and what refutes it

Expected: `CBOE-VXTH` in 30% to 50% of weeks, and a Sharpe ratio 0 to 0.15 above that of `SPY`, mostly from 2008. The harness's check of the excess over `SPY` will probably not pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `SPY`.
- The net Sharpe ratio is at or below that of `CBOE-VXTH` held all the time over the same days.
- The mean daily return of `CBOE-VXTH` less that of `SPY` is no higher on the days that the rule holds the calls than on the other days.
- That last gap is no longer above zero from 2011 on, where the NFCI's vintages exist. Then the result rests on revised values.
