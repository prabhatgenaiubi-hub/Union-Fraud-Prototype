# Union Bank Fraud Intelligence Hub Prototype

Production-ready prototype for EASE-aligned fraud operations and anomaly monitoring.

## Tech Stack

- Frontend: React + Vite + TypeScript
- Styling: Tailwind CSS
- Charts: Recharts
- Icons: Lucide React
- Data fetching/state: React Query
- Backend: FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- API Docs: Swagger/OpenAPI (`/docs`)

## Dataset Contract (Strict)

The system uses only these fields from the uploaded Excel sheet:

- transaction_id
- transaction_timestamp
- transaction_amount
- currency
- transaction_type
- transaction_channel
- customer_id
- account_number
- account_type
- account_open_days
- kyc_level
- customer_home_city
- card_network
- card_present_flag
- transactions_last_5_minutes
- transactions_last_1_hour
- transactions_last_24_hours
- amount_last_1_hour
- amount_last_24_hours
- avg_transaction_amount_30d
- max_transaction_amount_30d
- unique_beneficiaries_last_24h
- new_beneficiary_added_days
- failed_transactions_last_1h
- login_attempts_last_1h
- transaction_hour
- transaction_day_of_week

No manual fraud label is created in the dataset.

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── scripts/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── pages/
│   │   ├── styles/
│   │   └── types/
│   ├── package.json
│   └── .env.example
└── docker-compose.yml
```

## Backend Setup

1. Start PostgreSQL:

```bash
docker compose up -d postgres
```

2. Configure env:

```bash
cd backend
cp .env.example .env
```

3. Install dependencies and run API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

4. Open docs:

- Swagger: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json

## Local LLM Integration (Qwen2.5-14B-Instruct)

Assistant endpoint now supports local LLM mode via Ollama with model `qwen2.5:14b`.

### 1) Install Ollama (Windows)

- Download installer: https://ollama.com/download/windows
- Complete installation and ensure `ollama` command is available in terminal.

### 2) Pull Qwen model

```bash
ollama pull qwen2.5:14b
```

Or use project helper script:

```powershell
cd backend
powershell -ExecutionPolicy Bypass -File .\scripts\setup_ollama_qwen.ps1
```

### 3) Configure backend env

In `backend/.env`:

```env
ASSISTANT_MODE=hybrid
LLM_PROVIDER=ollama
LLM_ENABLED=true
LLM_TIMEOUT_SECONDS=120
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:14b
```

`ASSISTANT_MODE` options:
- `rule_based`: existing deterministic assistant only
- `hybrid`: LLM first, deterministic fallback if Ollama unavailable
- `llm`: prefer LLM; still falls back with explicit note when unavailable

### 4) Verify Ollama service

```bash
ollama list
```

Then call `POST /api/assistant/explain`; responses will include `engine=llm:ollama:qwen2.5:14b` in supporting signals when LLM is active.

## Frontend Setup

1. Configure env:

```bash
cd frontend
cp .env.example .env
```

2. Install and run:

```bash
npm install
npm run dev
```

3. Open app:

- http://localhost:5173

## Excel Import

### API upload

Use `POST /api/import/excel` with multipart form-data key: `file`.

### Script-based import

```bash
cd backend
python -m scripts.import_excel --path "C:/path/to/fraud_data.xlsx"
```

## Core API Endpoints

- `POST /api/import/excel`
- `GET /api/transactions`
- `GET /api/transactions/{transaction_id}`
- `GET /api/transactions/{transaction_id}/explanation`
- `GET /api/transactions/{transaction_id}/report`
- `GET /api/transactions/{transaction_id}/customer-message`
- `GET /api/dashboard/summary`
- `POST /api/assistant/explain`

## Derived Intelligence Layer

Application-layer derived outputs (not dataset columns):

- anomaly_score
- anomaly_band
- explanation_factors
- report_summary

The heuristic engine remains transparent and explainable using only provided fields (amount baselines, velocity, beneficiary churn proxy, authentication friction, timing oddities, account maturity, KYC sensitivity, and channel/card-present context).

## UX Screens

- Dashboard
- Transactions Explorer
- Transaction Detail Workspace
- Reports
- Assistant

## Notes

- Re-import is safe: transaction IDs are upserted by delete + insert strategy.
- Timestamps are parsed to UTC.
- Generated reports/messages/assistant interactions are persisted as artifacts.
