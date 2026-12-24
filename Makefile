# The project's values for labinacan.mk, from the answers to copier's questions.
DIST_NAME := open-familyoffice
PACKAGES := open_familyoffice
PROJECT_LINT := project-lint
# The deploy copies the store's evaluations, ledgers and graphs from the Modal Volume into
# STORE_COPY before it builds (scripts/store_from_volume.py, #300). The build reads that copy
# when it has its read_at.txt (site.STORE_READ_AT). A local build without it shows no
# paper data.
STORE_COPY := .store
DEPLOY_PREPARE := store-from-volume literature-map
# The site, with the units' pages (open_familyoffice/site/site.py).
BUILD_COMMAND = $(BUILD_WRAPPER) $(if $(wildcard $(STORE_COPY)/read_at.txt),env OPENFAMILYOFFICE_STORE=$(STORE_COPY)) uv run python -m open_familyoffice.site.site --output-dir $(DIST_DIR) --pdfs

include labinacan.mk

.PHONY: project-lint sample-run store-from-volume literature-index literature-map papers-index

# Copy the store from the Modal Volume, read-only, for the deploy's build (#300).
store-from-volume:
	uv run python scripts/store_from_volume.py $(STORE_COPY)

# Build docs/literature/README.md from per-review docs/literature/*.yaml files (#1086).
literature-index:
	uv run python -m open_familyoffice.site.literature

# Build papers/README.md from each paper's paper.yml metadata file (#1087).
papers-index:
	uv run python -m open_familyoffice.site.paper_index

# Build and verify docs/literature/map.json outside review PRs, with cache (#1086).
literature-map:
	env -u MODAL_TOKEN_ID -u MODAL_TOKEN_SECRET uv run python scripts/build_literature_map.py

# The project's own checks, which `make lint` runs: no word of another project.
project-lint:
# The template's files hold no word of this project (#6631).
	python3 scripts/check_leftovers.py
# The real registry loads, and one tick runs on it with no network (#105).
	uv run python scripts/check_registry.py
# Every literature review has valid per-review index metadata (#1086).
	uv run python -m open_familyoffice.site.literature --check
# Every paper has valid paper.yml metadata for papers/README.md (#1087).
	uv run python -m open_familyoffice.site.paper_index --check

# The site that CI's accessibility check opens: here, the example project's own site.
sample-run: build
