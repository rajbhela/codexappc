# Personal Expense Tracker API (Python 3.9 + PostgreSQL 18)

A production-ready starter application to track daily personal expenses on an Oracle OCI compute instance.

## Tech Stack
- **Python 3.9**
- **FastAPI** (REST API)
- **SQLAlchemy 2.x** (ORM)
- **PostgreSQL** (`psql (PostgreSQL) 18.3`)
- **Uvicorn** (ASGI server)

## Features
- Create daily expenses.
- Query expenses by date range.
- Use a built-in frontend to input expenses and display all expenses.
- Return a **formatted expense report** including:
  - total spend,
  - daily totals,
  - each expense with currency formatting.

## Project Structure
```
app/
  config.py
  database.py
  main.py
  models.py
  schemas.py
requirements.txt
.env.example
```

## 1) Configure environment

Copy and edit environment values:

```bash
cp .env.example .env
```

Example `DATABASE_URL` for local postgres on OCI compute instance:

```env
DATABASE_URL=postgresql+psycopg2://postgres:your_password@127.0.0.1:5432/expenses_db
```

## 2) Install dependencies

```bash
python3.9 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Create PostgreSQL database

```bash
psql -U postgres -h 127.0.0.1 -p 5432 -c "CREATE DATABASE expenses_db;"
```

## 4) Run API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open the frontend in a browser:

```
http://<OCI_COMPUTE_PUBLIC_IP>:8000/
```

## API Endpoints

### Health
```http
GET /health
```

### Create Expense
```http
POST /expenses
Content-Type: application/json

{
  "expense_date": "2026-04-01",
  "category": "Food",
  "description": "Lunch",
  "amount": 12.50
}
```

### Get All Expenses
```http
GET /expenses/all
```

### Get Formatted Expense Report
```http
GET /expenses?start_date=2026-04-01&end_date=2026-04-30
```

Sample response:

```json
{
  "period": {
    "start_date": "2026-04-01",
    "end_date": "2026-04-30"
  },
  "total_expense": "$42.50",
  "daily_totals": [
    {"date": "2026-04-01", "total": "$30.00"},
    {"date": "2026-04-02", "total": "$12.50"}
  ],
  "expenses": [
    {
      "id": 1,
      "expense_date": "2026-04-02",
      "category": "Food",
      "description": "Lunch",
      "amount": 12.5,
      "formatted_amount": "$12.50",
      "created_at": "2026-04-02T09:10:11.123456"
    }
  ]
}
```

## OCI Deployment Notes
- Open ingress rule for TCP port `8000` in OCI VCN/security list (or NSG).
- Ensure postgres is reachable from app host (`127.0.0.1` for local instance install).
- For service mode, use `systemd` to run uvicorn on reboot.

Example systemd service (`/etc/systemd/system/expense-api.service`):

```ini
[Unit]
Description=Expense Tracker API
After=network.target

[Service]
User=opc
WorkingDirectory=/home/opc/expense-app
EnvironmentFile=/home/opc/expense-app/.env
ExecStart=/home/opc/expense-app/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable expense-api
sudo systemctl start expense-api
sudo systemctl status expense-api
```
