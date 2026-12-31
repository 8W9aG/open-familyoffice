# ABT and JNJ medtech dual-momentum duel

## In brief

- **Claim:** Rotating into the stronger 126-day performer between `ABT` and `JNJ` under a 200-day trend filter avoids litigation overhangs.
- **Rule:** Monthly, hold the top 1 of `ABT` or `JNJ` by 126-day return when 200-day return is positive, at 15% volatility.
- **Result:** 8.01% a year, 14.33% volatility, Sharpe 0.29, Sortino 0.42, max drawdown -39.70%; candidate.

## Thesis

Both `ABT` and `JNJ` are dividend-aristocrat healthcare conglomerates exposed to periodic product-liability cycles ([medical-device-recalls-financial-impact.md](../../docs/literature/medical-device-recalls-financial-impact.md); [product-recall-wealth-impact.md](../../docs/literature/product-recall-wealth-impact.md)). Monthly dual-momentum rotation tests whether switching into the recent leader avoids protracted recall and talc or formula overhangs.

## Result

From `1962-11-02` to `2026-12-30` (`16,145` sessions), the duel returned 8.01% net per year with 14.33% volatility, a 0.29 Sharpe ratio, and a -39.70% maximum drawdown, sharply trailing buy-and-hold's 0.51 Sharpe and 1/N's 0.50 Sharpe. Market beta was 0.38 (highest in the suite), FF5+Mom alpha was -0.33% per year (SE 1.57%, R² 0.224), and post-2013 out-of-sample Sharpe was +0.60 versus +0.73. It passed DSR (0.989) for `candidate` but failed StepM, confirming that correlated same-sector switching whipsaws rather than compounds.
