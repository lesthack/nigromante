PYTHON ?= python3
PELICAN = $(PYTHON) -m pelican

.PHONY: dev build test

dev:
	$(PELICAN) content -s pelicanconf.py -o output-dev --listen --autoreload

build:
	$(PELICAN) content -s publishconf.py

test:
	$(PYTHON) -m pytest
