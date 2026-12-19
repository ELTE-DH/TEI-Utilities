.DEFAULT_GOAL = all
# Bash is needed for time, compgen, [[ and other builtin commands
SHELL := /bin/bash -o pipefail
RED := $(shell tput setaf 1)
GREEN := $(shell tput setaf 2)
NOCOLOR := $(shell tput sgr0)


# These targets do not show as possible target with bash completion
__extra-deps:
	@# Do extra stuff (e.g. compiling, downloading) before building the package
	@# exit 0
.PHONY: __extra-deps

__clean-extra-deps:
	@# e.g. @rm -rf stuff
	@exit 0
.PHONY: __clean-extra-deps

clean: __clean-extra-deps
	@rm -rf dist/ .pytest_cache/ $$(poetry env info -p)
.PHONY: clean

venv:
	@poetry install --no-root
.PHONY: venv

build: venv __extra-deps
	@poetry build
.PHONY: build

install: build
	 @poetry run pip install --upgrade dist/*.whl
.PHONY: install

download_model:
	@poetry run python -m spacy download en_core_web_sm
.PHONY: download_model

all: clean venv install download_model