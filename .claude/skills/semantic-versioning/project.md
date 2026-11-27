# This project's surfaces

The `semantic-versioning` skill reads this file. It lists the project's public surfaces, which grow as the units are built.

The package version is `open_familyoffice.__version__`.

## The surfaces

A change is **breaking** when it breaks one of these for a user of the project:

- **The Python API.** A public name in `open_familyoffice` is removed or renamed, or its signature changes in an incompatible way.
- **The units' formats.** A field of a dataset, a strategy, a portfolio or an evaluation is removed or renamed, or its meaning changes. A change to how a metric is computed changes its meaning.
- **The records.** A field of a record that the project publishes is removed or renamed, or its meaning changes. Evaluations and the ledgers of paper trades are such records.

The site, the config and the Make targets come from labinacan and the template. A change to them comes in through a new pin of `labinacan` or `copier update`, not in this project's code.

## How each one changed

```bash
last=$(git describe --tags --abbrev=0)
git diff "$last" -- open_familyoffice
```

## This project's own check

None yet.
