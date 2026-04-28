# Money Agents

Real-time global money flow monitor powered by a multi-agent architecture.

## Architecture

```
Coordinator Agent
├── Stocks Agent       (Alpaca Markets API)
├── Crypto Agent       (CoinGecko free API)
├── Real Estate Agent  (mock / Zillow-structured)
├── Bonds Agent        (mock / US Treasury-structured)
├── Commodities Agent  (mock / CME-structured)
├── Forex Agent        (mock / BIS-structured)
├── Derivatives Agent  (mock / CBOE-structured)
└── Private Equity Agent (mock / PitchBook-structured)
```

A lightweight scout classifier routes natural-language questions to the relevant domain agent(s) before aggregation.

## Quick start

### Backend (port 8090)

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/uvicorn server:app --port 8090 --reload
```

### Frontend (port 3090)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3090

### One-shot (backend only)

```bash
./start.sh
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness check |
| GET | `/api/flow/snapshot` | Current state of all 8 domain agents + coordinator summary |
| POST | `/api/flow/analyze` | Route a natural-language question `{"question": "..."}` |
| WS | `/api/flow/stream` | Push fresh snapshot every 30 s |
