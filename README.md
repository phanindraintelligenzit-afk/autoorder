# AutoOrder 🤖

**AI Order Management Agent System**

AutoOrder is an intelligent, multi-agent order management system that automates the entire order lifecycle — from intake and validation through inventory checking, pricing, approval routing, and fulfillment. Powered by LangGraph agents and a modern FastAPI + React stack.

## Features

- **7 AI Agents** powered by LangGraph for end-to-end order processing
- **Automated validation** of customers, products, credit limits, and pricing
- **Real-time inventory checking** and reservation
- **Smart approval routing** for exceptions (credit limits, low stock, anomalies)
- **Pricing engine** with configurable rules and discounts
- **Full workflow tracing** — see every agent decision in the timeline
- **Dashboard** with real-time order metrics and KPIs
- **Approval queue** for human-in-the-loop decisions
- **REST API** for integration with existing systems
- **Docker deployment** for easy setup

## Architecture

```
┌─────────┐     ┌──────────┐     ┌──────────┐     ┌─────────┐
│ Intake  │ ──▶ │ Validate │ ──▶ │Inventory │ ──▶ │ Pricing │
│ Agent   │     │  Agent   │     │  Agent   │     │  Agent  │
└─────────┘     └──────────┘     └──────────┘     └─────────┘
                                                      │
                                                      ▼
┌─────────┐     ┌──────────┐     ┌──────────────────────┐
│Fulfill  │ ◀── │ Approve  │ ◀── │   Orchestration      │
│ Agent   │     │  Agent   │     │      Agent           │
└─────────┘     └──────────┘     └──────────────────────┘
```

### Agents

| Agent | Responsibility |
|-------|---------------|
| **OrderIntakeAgent** | Parses and normalizes incoming orders from any source |
| **ValidationAgent** | Validates customer identity, SKU existence, credit limits |
| **InventoryAgent** | Checks real-time stock availability, reserves inventory |
| **PricingAgent** | Applies pricing rules, discounts, calculates totals |
| **OrchestrationAgent** | Coordinates the workflow, manages state, routes decisions |
| **ApprovalAgent** | Routes exceptions to human approvers with context |
| **FulfillmentAgent** | Pushes approved orders to ERP, generates confirmations |

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy (async), PostgreSQL |
| **AI Agents** | LangGraph |
| **Frontend** | React 18, TypeScript, Vite, Recharts |
| **Infrastructure** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions |

## Quick Start

### Docker (recommended)

```bash
git clone https://github.com/phanindraintelligenzit-afk/autoorder.git
cd autoorder
docker compose up --build
```

The app will be available at:
- Frontend: http://localhost
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Setup

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/orders` | Submit a new order |
| `GET` | `/api/orders` | List orders (with filters) |
| `GET` | `/api/orders/{id}` | Get order details |
| `GET` | `/api/orders/{id}/status` | Get workflow trace |
| `PATCH` | `/api/orders/{id}/approve` | Approve/reject order |
| `GET` | `/api/orders/dashboard/metrics` | Dashboard metrics |

## Example: Submit an Order

```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "items": [
      {"product_id": 101, "quantity": 2},
      {"product_id": 102, "quantity": 1}
    ]
  }'
```

## License

MIT License — see [LICENSE](LICENSE) for details.

---

Built with LangGraph, FastAPI, and React.