# Teding order management prototype

This repository contains a FastAPI prototype for managing master data, sales orders, and work orders for furniture production workflows. It offers CRUD APIs for clients, articles, employees, and orders as well as a dashboard endpoint that aggregates KPI-style metrics.

## Getting started

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the development server:

```bash
uvicorn app.main:app --reload
```

The application uses SQLite (`database.db`) stored in the project root. Tables are created automatically at startup.

## Available endpoints

- `POST /clients`, `GET /clients`, `PATCH /clients/{id}`, `DELETE /clients/{id}`
- `POST /articles`, `GET /articles`, `PATCH /articles/{id}`
- `POST /employees`, `GET /employees`
- `POST /sales-orders`, `GET /sales-orders`, `PATCH /sales-orders/{id}`
- `POST /work-orders`, `GET /work-orders`, `GET /work-orders/{id}`, `PATCH /work-orders/{id}`
- `GET /dashboard` – returns totals by status for sales and work orders and a list of open work orders

All work order statuses follow the required life-cycle: `Napraviti RN`, `Napravljen RN`, `Radi se`, `Zavrsen`.

## Running tests

```bash
pytest
```
