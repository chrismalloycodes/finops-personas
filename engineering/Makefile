.PHONY: demo build test load policy reclaim clean

demo:
	docker compose up --build

build:
	docker compose build

test:
	PYTHONPATH=. python3 -m unittest discover -s tests -v

load:
	python3 scripts/load-generator.py --url http://localhost:8080 --duration 45

policy:
	python3 scripts/policy-check.py k8s/*.yaml

reclaim:
	python3 scripts/reclaim.py --inventory data/inventory.json

clean:
	docker compose down --remove-orphans
