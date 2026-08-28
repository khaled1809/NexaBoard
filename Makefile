.PHONY: up down build logs test backend-test frontend-test format clean

up:
	docker compose up --build

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

test:
	docker compose run --rm -e USE_SQLITE=true -e SEED_DEMO=false backend python manage.py test
	docker compose run --rm --build frontend-test

backend-test:
	docker compose run --rm -e USE_SQLITE=true -e SEED_DEMO=false backend python manage.py test

frontend-test:
	docker compose run --rm --build frontend-test

clean:
	docker compose down -v --remove-orphans
