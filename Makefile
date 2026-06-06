PYTHON := python
VENV := .venv

.PHONY: setup test docker-build docker-up

setup:
	bash scripts/setup_env.sh

test:
	$(PYTHON) -m pytest -q

docker-build:
	docker build -t datasherlock:latest .

docker-up:
	docker compose up --build --abort-on-container-exit
