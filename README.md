# W4111 Web Application Project — Ketaki Dabade (kvd2112)

Columbia COMS W4111 — submission for the Web Application assignment (Tasks 1–6).

A FastAPI REST service over the **`classicmodels`** MySQL sample database, exposing
`customers`, `orders`, and `orderdetails`. Architecture follows the template's three layers:
**routes → resources → data service**.

## What's implemented

| Task | Deliverable | File |
|------|-------------|------|
| 1 | `MySQLDataService` (env-driven config, parameterized SQL, composite-PK support, column whitelist) | `app/services/MySQLDataService.py` |
| 2 | `CustomerResource` + Pydantic models, backed by MySQL | `app/resources/CustomerResource.py` |
| 3 | `OrderResource` + Pydantic models, backed by MySQL | `app/resources/OrderResource.py` |
| 4 | `OrderDetailsResource` with composite key `(orderNumber, productCode)` | `app/resources/OrderDetailsResource.py` |
| 5 | FastAPI routes wired in `main.py` | `app/main.py` |
| 6 | Test notebook + PDF export | `tests/classicmodels_demo.ipynb`, `tests/classicmodels_demo.pdf` |

## API endpoints

| Resource | Path | Methods |
|----------|------|---------|
| Customers | `/customers` | GET, POST |
| Customer | `/customers/{customerNumber}` | GET, PUT, DELETE |
| Orders | `/orders` | GET, POST |
| Order | `/orders/{orderNumber}` | GET, PUT, DELETE |
| OrderDetails | `/orderdetails` | GET, POST |
| OrderDetails (per order) | `/orders/{orderNumber}/orderdetails` | GET |
| OrderDetail (composite key) | `/orders/{orderNumber}/orderdetails/{productCode}` | GET, PUT, DELETE |

`GET` on collections accepts equality-template query params (e.g.
`/customers?country=USA`, `/orders?customerNumber=103`).
Returns `404` when a row is missing and `400` when input is invalid.

Interactive docs (Swagger UI): `http://localhost:8000/docs`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit .env with your MySQL credentials
```

The `classicmodels` sample database must be loaded in your local MySQL.
If not already loaded:

```bash
curl -sL https://www.mysqltutorial.org/wp-content/uploads/2018/03/mysqlsampledatabase.zip -o /tmp/cm.zip
unzip -p /tmp/cm.zip mysqlsampledatabase.sql | mysql -u root -p
```

## Run

```bash
python -m app.main
# or:
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open http://localhost:8000/docs

## Tests / demo notebook

`tests/classicmodels_demo.ipynb` exercises the implementation in three layers:

1. Direct `MySQLDataService` calls
2. Resource-layer calls (`CustomerResource`, `OrderResource`, `OrderDetailsResource`)
3. HTTP calls via `httpx` against the running server (start the server first)

The notebook covers list/filter, get-by-id, create/update/delete, the 404 path, and
the composite-key flow for order details. A rendered PDF lives at
`tests/classicmodels_demo.pdf`.

## Configuration

All environment-specific values come from `.env` (see `.env.example`):

| Var | Purpose |
|-----|---------|
| `APP_NAME`, `HOST`, `PORT` | FastAPI app |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | MySQL connection |

`.env` is git-ignored — credentials are never committed.

## Project layout

```
app/
  main.py                          # FastAPI app + routes (Task 5)
  resources/
    AbstractBaseResource.py
    CustomerResource.py            # Task 2
    OrderResource.py               # Task 3
    OrderDetailsResource.py        # Task 4
    HarryPotterResource.py         # template sample (kept for reference)
  services/
    AbstractBaseDataService.py
    MySQLDataService.py            # Task 1
    JSONFileDataService.py         # template sample
data/
  harry_potter_data.json           # template sample data
tests/
  classicmodels_demo.ipynb         # Task 6
  classicmodels_demo.pdf           # Task 6 (PDF export)
  test_json_data_service.py        # template tests
  test_main.py                     # template tests
```
