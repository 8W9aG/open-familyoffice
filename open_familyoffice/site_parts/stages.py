"""The command line's helpers of the site build: its stages and its output folder (#2803).

:mod:`open_familyoffice.site.site` gives labinacan's build its sections. This module says the stage
of each section when it starts, so a build that runs for many minutes is never silent.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

# What each section of the build writes, said when it starts (#2803). The last one has no
# section of its own: labinacan writes its sections after ours, so its line comes before them.
BUILD_STAGES = ("Writing the units' pages and the home page", "Writing the graphs' pages",
                "Copying the zoom script", "Copying the Monte Carlo chart's script",
                "Writing labinacan's sections: Changelog, the reviews, Research and its PDFs,"
                " Posts")  # fmt: skip


Section = Callable[[Any], None]  # a section of the build, which takes labinacan's renderer


def staged(names: Sequence[str], sections: Sequence[Section]) -> tuple[Section, ...]:
    """The sections, each of which first says its stage (labinacan's ``Stages``, #2803).

    A build can run for many minutes. Without these lines it prints nothing until "Wrote N
    pages". When ``names`` has one name more than ``sections``, a last section only says
    that stage, so the line marks where labinacan's own sections start.

    Args:
        names: The stages, one for each section, and at most one more.
        sections: The sections, which take labinacan's renderer.

    Returns:
        The sections to give to labinacan's build.

    Raises:
        ValueError: ``names`` doesn't have one name for each section, or one more.
    """
    if len(names) - len(sections) not in (0, 1):
        raise ValueError(f"{len(names)} stages for {len(sections)} sections")
    stages = Stages(len(names))

    def say(name: str, section: Section | None) -> Section:
        """The section that says its stage, then runs.

        Args:
            name: The stage.
            section: The section, or None for a stage with no section of its own.

        Returns:
            The section to give to labinacan's build.
        """

        def run(render: Any) -> None:
            """Say the stage, then run the section.

            Args:
                render: labinacan's renderer.
            """
            stages.next(name)
            if section is not None:
                section(render)

        return run

    padded = [*sections, None][: len(names)]  # the marker's stage has no section
    # The padding makes both lengths the same, so strict= never changes the result.
    pairs = zip(names, padded, strict=True)  # pragma: no mutate, equivalent
    return tuple(say(name, section) for name, section in pairs)


def output_dir(argv: list[str] | None) -> Path:
    """Read ``--output-dir`` from ``argv`` (or ``sys.argv``), defaulting to ``dist``.

    Args:
        argv: Command-line arguments, or None for ``sys.argv[1:]``.

    Returns:
        The output directory path.
    """
    import argparse

    # None is falsy in argparse too, so False and None disable --help identically.
    parser = argparse.ArgumentParser(add_help=False)  # pragma: no mutate
    parser.add_argument("--output-dir", default="dist")
    parsed, _ = parser.parse_known_args(argv)
    return Path(parsed.output_dir)
