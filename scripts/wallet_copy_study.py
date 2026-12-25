"""Run the experiments of the paper on the wallet-copy family (#3041).

Each member's run is the harness's own contract replay (``event_replay.replay``) on the series
that ``scripts/backtest.py`` read. It must match the member's recorded backtest
(``backtests/<member>.json``) in each period. The two other experiments read the same
contracts. :func:`wallet_copy_measures.persistence` asks whether skill at a cut-off predicts
the next 30 days. :func:`wallet_copy_measures.follow_gains` asks what a follower earns at each
delay after a followed wallet's trade. No run here is a new trial: each is a diagnostic of the
recorded rules. The results go to ``papers/polymarket-wallet-copy/results.jsonl``:

    uv run python scripts/wallet_copy_study.py

The series is in the store of ``scripts/pull_series.py``
(``volume-staging/prediction-markets``), or in a member's local backtest store. Copy it there
from the Volume's ``observations/polymarket-wallets``. The bills are in
the shared local cache.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import taker_flow_fade_measures as tm  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import event_replay as er  # noqa: E402
from open_familyoffice.betting.contract_fills import venue_fee  # noqa: E402
from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "polymarket-wallet-copy"
FAMILY = "polymarket-btc-daily-wallet-copy-top"
MEMBERS = (FAMILY, "polymarket-btc-daily-wallet-copy-consensus",
           "polymarket-btc-daily-wallet-copy-random")  # fmt: skip
OUT = ROOT / "papers" / SLUG / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
STAGING = CACHE / "volume-staging" / "prediction-markets"  # the store of pull_series.py
SHARED = CACHE / "backtests" / "shared"  # the bills
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
STEP = timedelta(days=30)  # the gap between the persistence cut-offs
SHARES = 100.0  # the shares of the fee's quote, so that its rounding is small


def fee_of(contract: Contract, when: datetime, price: float) -> float:  # pragma: no cover
    """The venue's taker fee of one share at ``price``, at ``when``.

    Args:
        contract: The market.
        when: The time of the fill.
        price: The price of one share of the side bought.

    Returns:
        The fee, in dollars.
    """
    return venue_fee(contract, None)(when)(price, SHARES, False) / SHARES


def member_lines(
    registry: units.Registry, contracts: list[Contract], bills: list[dict[str, Any]]
) -> list[dict[str, Any]]:  # pragma: no cover
    """Each member's record, its replay's match with it, its positions and its curve.

    Args:
        registry: The registry.
        contracts: The series' contracts.
        bills: The bill rate's stored lines.

    Returns:
        The lines.

    Raises:
        SystemExit: A replay differs from its record.
    """
    lines = []
    for member in MEMBERS:
        unit = registry.strategies[member]
        recorded = json.loads((ROOT / "backtests" / f"{member}.json").read_text())
        at = datetime.fromisoformat(recorded["run"])
        known = [c for c in contracts if c.opened <= at]
        rep = er.replay(known, er.step_for(unit), unit.parameters, at, bills,
                        every=er.step_of(unit.horizon))  # fmt: skip
        diff = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
        if diff > TOLERANCE:
            raise SystemExit(f"{member}: the replay differs from the record by {diff:.2e}")
        lines += [
            {**tm.record_line(recorded), "member": member},
            {"experiment": "replication", "member": member, "max_diff": diff,
             "periods": len(rep.returns)},
            {"experiment": "positions", "member": member, "orders": rep.orders,
             "filled": rep.filled, "fees": rep.fees, "staked": rep.staked,
             **wm.summary(list(rep.position_returns)),
             "won": sum(r > 0 for r in rep.position_returns)},
            {**tm.curve_line(rep), "member": member},
        ]  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Stages

    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store

    stages = Stages(4)
    stages.next("Loading the contracts")
    registry = units.load()
    unit = registry.strategies[FAMILY]
    sources = er.series_of(registry, unit)
    found = next((Store(c) for c in (CACHE / "backtests" / FAMILY, STAGING)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"no store holds {sources}: copy them from the Volume first")
    at = datetime.fromisoformat(json.loads((ROOT / "backtests" / f"{FAMILY}.json").read_text())
                                ["run"])  # fmt: skip
    contracts = er.load(found, sources, at, er.venues_of(registry, [unit]))
    bills = Store(SHARED).records(RISK_FREE, DAILY)
    stages.next("Replaying the three members")
    lines = member_lines(registry, contracts, bills)
    stages.next("Measuring the persistence of skill")
    markets = wm.settled_markets(contracts)
    first, last = markets[0].settled, markets[-1].settled
    cutoffs = [first + STEP * k for k in range(1, (last - first) // STEP + 1)]
    rows = wm.persistence(markets, cutoffs)
    lines += [{"experiment": "persistence", "rows": rows},
              {"experiment": "deciles", "rows": wm.by_decile(rows)}]  # fmt: skip
    stages.next("Measuring the follower's gain at each delay")
    lines += wm.gain_lines(wm.follow_gains(contracts, fee_of))
    lines.append({"experiment": "sample", "markets": len(contracts), "settled": len(markets),
                  "trades": sum(len(c.trades) for c in contracts),
                  "wallets": len({t.wallet for c in contracts for t in c.trades}),
                  "first": first.isoformat(), "last": last.isoformat()})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
