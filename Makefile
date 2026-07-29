.PHONY: install train test run

install:
	python -m pip install -r requirements.txt
	python -m pip install --no-deps -e .

train:
	python scripts/train.py

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

run:
	PYTHONPATH=src python -m mission_supply.api
