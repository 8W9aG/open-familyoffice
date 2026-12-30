# Post-earnings drift in small US banks

Issue #4954 asked for this test. The idea comes from section 8 of [the report on MVBF](../../docs/tickers/MVBF.md), with `data_through: 2026-12-29`. This thesis is committed before any test.

## The claim

A small bank's price goes on rising for about 60 sessions after an earnings release with a positive surprise. So a basket of such banks earns more, net of costs, than the equal-weighted basket of all of them.

## The mechanism

Investors expect a quarter's earnings to be near those of the same quarter a year before. They don't use what the last surprise says about the next one, so the price takes in the news slowly. [Bernard and Thomas](../../docs/literature/post-earnings-drift.md) found that the drift is larger in small firms: 5.32% between the top and bottom deciles over 60 days, against 2.74% in large firms. Few analysts follow a small bank, and a large fund can't trade it. The loser is the holder who sells too early after good news.

There are three reasons to doubt it:

- **Costs.** The same paper puts a small firm's round trip, doubled for both legs, at about 6% a quarter. That is more than the drift.
- **Later evidence.** [Our study of about 860 larger stocks a year](../../docs/analyses/event-surprise-wide.md) found no drift after a surprise that held after 2023. It tested 1 to 5 sessions.
- **The same quarter a year before isn't what the market expects of a bank.** Provisions for loan losses, and sales of a business, move a bank's EPS in ways that analysts can foresee.

## The sources

Bernard and Thomas (1989), with a sample from 1974 to 1986. The idea also carries hindsight from one stock: `MVBF` fell on after its miss of 2026-10-29. So `MVBF` isn't in the basket.

The dependency graph has no edge for this rule, and the rule uses none.

## The rule

- **Units:** the banks of [`small-banks`](../baskets/small-banks.yaml). Each traded under USD 10 million a day over its first 12 months from January 2013. Neither later size nor a return chose any of them.
- **Signal:** `earnings(sue)`, the change of diluted EPS from the same quarter a year before, over the standard deviation of the 8 changes before it. It is read when both the 8-K and the EPS are public.
- **Hold:** each bank with a positive SUE, for 87 calendar days after its release, in equal shares.
- **Limits:** a price of USD 5 or more as it traded, and a median traded value of USD 250,000 a day over 60 sessions.
- **Trading:** a weight moves only when its target differs from it by over a quarter.
- **Idle money** is in three-month Treasury bills.

The parameters were set before any return was read. There is one run, and it counts as a trial in the family of [`pead-sp100-sue`](pead-sp100-sue.md).

## Expected, and refuted if

I expect a small positive excess before costs, and none after them.

**The claim is refuted if** the mean daily return over the equal-weighted basket, net of costs, isn't above zero by two standard errors. The standard error allows for autocorrelation (Newey and West).
