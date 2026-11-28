"""The project's one Modal app: the hourly tick (``open_familyoffice.tick``).

Its one function runs at minute 7 of each hour, UTC. It pulls the data that strategies
need, records it, and lets the strategies and portfolios act in paper trading. What it
records stays on the Modal Volume ``open-familyoffice-data``, mounted at ``/data``.

The image installs the dependencies of ``[project]`` in ``pyproject.toml``, read with
``tomllib``. Modal's own reader of that file rejects the brand's arrays of mixed types,
which TOML 1.0 allows. The image then adds the package and the registry.

The Modal secret ``open-familyoffice`` gives the data sources' keys, such as
``FRED_API_KEY``, and EDGAR's contact, ``SEC_USER_AGENT``. The ``modal`` workflow writes
the secret from the repository's secrets, and deploys this file:

    uvx --from modal==1.6.4 modal deploy scripts/modal_app.py
"""

import tomllib
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
DATA = "/data"  # the Volume's mount: the store's root

PYPROJECT = ROOT / "pyproject.toml"
# Read where the image is built. Modal imports this file again in the container, where the
# file isn't (ROOT is "/" there), and the image is built by then.
DEPENDENCIES = (
    tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["dependencies"]
    if PYPROJECT.is_file()
    else []
)

app = modal.App("open-familyoffice")
volume = modal.Volume.from_name("open-familyoffice-data", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(*DEPENDENCIES)
    .add_local_python_source("open_familyoffice")
    .add_local_dir(str(ROOT / "registry"), remote_path="/root/registry")
)


@app.function(
    image=image,
    volumes={DATA: volume},
    secrets=[modal.Secret.from_name("open-familyoffice")],
    schedule=modal.Cron("7 * * * *"),
    timeout=30 * 60,
)
def tick() -> None:
    """Run one tick on the Volume, then commit what it wrote."""
    from open_familyoffice.tick import main

    main(Path(DATA))
    volume.commit()
