.PHONY: dev-backend check test

dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

check:
	cd backend && mypy app

test:
	cd backend && pytest
