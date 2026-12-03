PYTHON ?= python3
PELICAN = $(PYTHON) -m pelican

.PHONY: dev build dev-relatos build-relatos test

dev:
	$(PELICAN) content -s pelicanconf.py -o output-dev --listen --autoreload

build:
	$(PELICAN) content -s publishconf.py

dev-relatos:
	$(PELICAN) content -s relatosconf.py -o output-relatos-dev --listen --autoreload

build-relatos:
	$(PELICAN) content -s publishrelatosconf.py

test:
	$(PYTHON) -m pytest
