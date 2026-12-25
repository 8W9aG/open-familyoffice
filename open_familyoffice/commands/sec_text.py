"""The ``sec-text`` CLI command (#568)."""

from pathlib import Path

import click


@click.command("sec-text")
@click.argument("ciks", nargs=-1, required=True, type=int)
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option(
    "--dictionary-url",
    default=None,
    type=str,
    help="HTTPS URL of the Loughran-McDonald Master Dictionary CSV for the Volume.",
)
@click.option(
    "--dictionary-version",
    default=None,
    type=str,
    help="Optional version label to record for the downloaded dictionary.",
)
def command(
    ciks: tuple[int, ...],
    root: Path,
    dictionary_url: str | None = None,
    dictionary_version: str | None = None,
) -> None:
    """Keep the text of companies' 10-K, 10-Q and S-1 filings, and record its measures (#568).

    Args:
        ciks: The companies' central index keys, such as 320193.
        root: The store's root.
        dictionary_url: Optional HTTPS URL of the Loughran–McDonald Master Dictionary CSV.
        dictionary_version: Optional version label to record with the dictionary.
    """
    from datetime import UTC, datetime

    from open_familyoffice.data.filings import filings, spinoffs, tone
    from open_familyoffice.data.markets import fetchers
    from open_familyoffice.store.store import Store

    dictionary = None
    if dictionary_url is not None:
        dictionary = tone.load_dictionary(root, url=dictionary_url, version=dictionary_version)
        click.echo(f"dictionary: {dictionary.version}")
    get = spinoffs.retried(spinoffs.paced(fetchers._sec))  # a long pull meets server errors
    for cik in ciks:
        new, revised = filings.pull(Store(root), cik, get, datetime.now(UTC), dictionary=dictionary)
        click.echo(f"{cik}: {new} new and {revised} revised measures")
