# Predictive AgentMesh 🤝

> A proactive AI negotiation ecosystem that eliminates decision friction before it arises.

## What It Does

Each user gets an AI agent. Agents **predict conflicts**, **simulate outcomes**, and **negotiate proactively** — delivering optimized decisions instantly with zero back-and-forth.

## Architecture

```
Client (REST / Telegram / Web)
         ↓
   FastAPI (REST API)
         ↓
┌────────────────────────────────┐
│  Agent Service                 │
│  Simulation Engine ⭐ (edge)  │
│  Negotiation Engine            │
│  Personality Engine            │
│  Memory Store                  │
└────────────────────────────────┘
         ↓
PostgreSQL + Redis
```

## Quick Start (Local Dev — No Docker)

```bash
# 1. Enter project directory
cd agentmesh

# 2. Create virtual env
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy env template
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux
# → Edit .env: set DATABASE_URL, GEMINI_API_KEY etc.

# 5. Start Postgres + Redis (or use Docker)
docker run -d -p 5432:5432 -e POSTGRES_USER=agentmesh -e POSTGRES_PASSWORD=agentmesh -e POSTGRES_DB=agentmesh_db postgres:16-alpine
docker run -d -p 6379:6379 redis:7-alpine

# 6. Run the server
uvicorn app.main:app --reload --port 8000

# 7. Open Swagger UI
# http://localhost:8000/docs
```

## Quick Start (Docker Compose)

```bash
copy .env.example .env
# Edit .env with your API keys
docker-compose -f docker/docker-compose.yml up --build
```

## Demo Negotiation Flow

```
1. POST /api/v1/agents/         → Create Agent A (Alice)
2. POST /api/v1/agents/         → Create Agent B (Bob)
3. POST /api/v1/simulate/       → Run simulation (ranked options)
4. POST /api/v1/negotiations/run → Full negotiation, instant result
```

Or run the seed script:

```bash
python scripts/seed_data.py
```

## Core API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| `POST` | `/api/v1/agents/` | Create user + agent |
| `GET`  | `/api/v1/agents/{id}` | Get agent profile |
| `PUT`  | `/api/v1/agents/{id}/personality` | Update personality |
| `GET`  | `/api/v1/agents/{id}/memory` | Behavioral memory |
| `POST` | `/api/v1/simulate/` | Run pre-negotiation simulation |
| `POST` | `/api/v1/negotiations/run` | Sync negotiation (demo) |
| `POST` | `/api/v1/negotiations/` | Async negotiation (prod) |
| `GET`  | `/api/v1/negotiations/{id}` | Status + rounds |
| `GET`  | `/api/v1/negotiations/{id}/result` | Final decision |

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI + Uvicorn |
| Database | PostgreSQL (async SQLAlchemy) |
| Cache | Redis |
| AI | Google Gemini 1.5 Flash |
| External Data | Tavily API (optional) |
| TTS | gTTS (optional) |
| Proof | SHA-256 (Blockchain Phase 2) |

## Negotiation Example Response

```json
{
  "negotiation_id": 1,
  "decision": "Indian Restaurant (₹360)",
  "split": [192.0, 168.0],
  "confidence": 0.812,
  "proof_hash": "3f4a9c...",
  "summary": "Agreed on Indian restaurant under budget for both agents."
}
```

## MVP Scope

- [x] 2-agent negotiation
- [x] Personality memory (with online updates)
- [x] Pre-simulation engine (rules-based scoring)
- [x] REST API (FastAPI)
- [x] SHA-256 proof layer prep
- [ ] Telegram bot interface (Phase 2)
- [ ] Multi-agent marketplace (Phase 2)
- [ ] Blockchain proof (Phase 2)

## Project Structure

```
agentmesh/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Settings
│   ├── dependencies.py      # DI: DB, Redis
│   ├── api/v1/              # REST routes
│   ├── core/                # Business logic
│   │   ├── agent/           # Agent factory & manager
│   │   ├── negotiation/     # Engine, state machine, strategies
│   │   ├── simulation/      # Simulator & scoring
│   │   ├── personality/     # Profile & updater
│   │   └── memory/          # Memory store
│   ├── db/                  # Models, session, CRUD
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # LLM, Tavily, TTS
│   ├── workers/             # Background tasks
│   └── utils/               # Logger, hashing, helpers
├── docker/                  # Dockerfile + compose
├── scripts/                 # seed_data.py
└── requirements.txt
```
