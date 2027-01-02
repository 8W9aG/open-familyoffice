"""Report large close changes after runs of zero volume in a local price store."""

import argparse
import json
from pathlib import Path


def scan(path: Path) -> list[str]:
    """Return flags for one Alpha Vantage daily observation file.

    Args:
        path: JSON lines for one ticker, with later revisions appended.
    """
    rows = {}
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            rows[row["time"][:10]] = row["values"]
    flags = []
    run = 0
    previous = 0.0
    for day, values in sorted(rows.items()):
        close = values["Close"]
        if run >= 10 and (close > 2 * previous or close < previous / 2):
            flags.append(f"{path.stem} {day} {run} {previous:g} {close:g}")
        run = run + 1 if values["Volume"] == 0 else 0
        previous = close
    return flags


def main() -> None:
    """Print the ticker, date, preceding run length and two closes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="observations/alpha-vantage-prices")
    for path in sorted(parser.parse_args().directory.glob("*.jsonl")):
        for flag in scan(path):
            print(flag)


if __name__ == "__main__":
    main()
