## In brief

- **Claim:** Downstream AI-compute momentum (`NVDA`) leads `PWR` data-center power-grid backlog expansion (Rajgopal, Shevlin and Venkatachalam, 2003).
- **Rule:** Weekly, hold `PWR` at 25% target vol when `NVDA` 63-day return and `PWR` 126-day return are both positive; else bills.
- **Result:** +5.16%/yr, Sharpe +0.263, DD −55.18%, DSR 0.917 over 6,959 days; rejected.

## Thesis

Power-hungry AI data centers require large-load substations and high-voltage interconnects built by Quanta Services. Conditioning `PWR` trend exposure on positive 63-day `NVDA` returns tests whether downstream compute demand filters grid-infrastructure cycles.

## Result

From `1999-04-27` to `2026-12-23` (6,959 trading days), `pwr-hyperscaler-grid-lead` returned +5.16%/yr at 17.73% volatility (Sharpe +0.263, Sortino +0.382, max drawdown −55.18%, DSR 0.917), earning a `rejected` verdict. Across 81 trades (47.6% in market), it cut `PWR`'s −97.07% buy-and-hold drawdown by 41.9 percentage points but missed the DSR threshold because `NVDA` only became a power-grid demand proxy after 2022. Post-1999 OOS Sharpe was +0.448 versus +0.523 for buy-and-hold.

## Caveats

- Gaming-GPU cycles in 1999–2020 had little fundamental link to utility transmission construction, causing false exits.
- Exposure-null (`p = 0.863`) confirms no timing edge over exposure-matched buy-and-hold.
