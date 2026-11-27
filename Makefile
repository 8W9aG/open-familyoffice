# The project's values for labinacan.mk, from the answers to copier's questions.
DIST_NAME := open-familyoffice
PACKAGES := open_familyoffice
PROJECT_LINT := project-lint
# The site, with the units' pages (open_familyoffice/site.py).
BUILD_COMMAND = $(BUILD_WRAPPER) uv run python -m open_familyoffice.site --output-dir $(DIST_DIR)

include labinacan.mk

.PHONY: project-lint sample-run

# The project's own checks, which `make lint` runs: no word of another project.
project-lint:
	python3 scripts/check_leftovers.py

# The site that CI's accessibility check opens: here, the example project's own site.
sample-run: build
