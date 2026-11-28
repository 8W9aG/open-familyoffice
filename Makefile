# The project's values for labinacan.mk, from the answers to copier's questions.
DIST_NAME := open-familyoffice
PACKAGES := open_familyoffice
PROJECT_LINT := project-lint
# The site, with the units' pages (open_familyoffice/site.py).
BUILD_COMMAND = $(BUILD_WRAPPER) uv run python -m open_familyoffice.site --output-dir $(DIST_DIR) --pdfs

include labinacan.mk

.PHONY: project-lint sample-run

# The project's own checks, which `make lint` runs: no word of another project.
project-lint:
# The template's files hold no word of this project (#6631).
	python3 scripts/check_leftovers.py
# The real registry loads, and one tick runs on it with no network (#105).
	uv run python scripts/check_registry.py

# The site that CI's accessibility check opens: here, the example project's own site.
sample-run: build
