.PHONY: install test

install:
	pip install -e .

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v
