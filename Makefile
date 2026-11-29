# The project's values for labinacan.mk, from the answers to copier's questions.
DIST_NAME := open-familyoffice
PACKAGES := open_familyoffice
PROJECT_LINT := project-lint
# The deploy copies the store's evaluations, ledgers and graphs from the Modal Volume into
# STORE_COPY before it builds (scripts/store_from_volume.py, #300). The build reads that copy
# when it has its read_at.txt (site.STORE_READ_AT). A local build without it shows no
# paper data.
STORE_COPY := .store
DEPLOY_PREPARE := store-from-volume
# The site, with the units' pages (open_familyoffice/site.py).
BUILD_COMMAND = $(BUILD_WRAPPER) $(if $(wildcard $(STORE_COPY)/read_at.txt),env OPENFAMILYOFFICE_STORE=$(STORE_COPY)) uv run python -m open_familyoffice.site --output-dir $(DIST_DIR) --pdfs

include labinacan.mk

.PHONY: project-lint sample-run store-from-volume

# Copy the store from the Modal Volume, read-only, for the deploy's build (#300).
store-from-volume:
	uv run python scripts/store_from_volume.py $(STORE_COPY)

# The project's own checks, which `make lint` runs: no word of another project.
project-lint:
# The template's files hold no word of this project (#6631).
	python3 scripts/check_leftovers.py
# The real registry loads, and one tick runs on it with no network (#105).
	uv run python scripts/check_registry.py

# The site that CI's accessibility check opens: here, the example project's own site.
sample-run: build
