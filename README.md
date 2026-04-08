# 🥬 FreshOps AI

**Intelligent Fresh Produce Operations Agent for Retail**

A production-grade multi-agent, multi-modal Generative AI system built with **Google ADK** and deployed on **Vertex AI Agent Engine**. Designed for grocery retail operations similar to ASDA, Tesco, or Sainsbury's fresh food departments.

![Architecture](https://img.shields.io/badge/Architecture-Multi--Agent-blue)
![Framework](https://img.shields.io/badge/Framework-Google_ADK-orange)
![Cloud](https://img.shields.io/badge/Cloud-GCP_Vertex_AI-4285F4)
![Python](https://img.shields.io/badge/Python-3.11+-green)
![Status](https://img.shields.io/badge/Status-Production_Ready-brightgreen)

---

## 🎯 What It Does

FreshOps AI helps store associates and department managers operate fresh produce departments through **four specialist AI agents**, orchestrated by a root agent that intelligently routes requests based on intent and modality:

| Agent | Model | Capability |
|---|---|---|
| 🧠 **Orchestrator** | Gemini 2.0 Flash | Intent classification + routing to specialist agents |
| 📸 **Quality Vision** | Gemini 2.0 Pro | Analyzes shelf photos → assesses freshness → triggers markdowns |
| 📋 **Policy Search** | Gemini 2.0 Flash | RAG-powered lookup of policies, SOPs, seasonal guides |
| 📦 **Replenishment** | Gemini 2.0 Pro | Recommends order quantities using sales + weather + events |
| 📊 **Reporting** | Gemini 2.0 Flash | Generates waste, markdown efficiency, and KPI reports |

---

## 🏗️ Architecture

```
                        ┌──────────────────────────┐
                        │   Streamlit Frontend     │
                        │   (Cloud Run)            │
                        └────────────┬─────────────┘
                                     │
                        ┌────────────▼─────────────┐
                        │ Vertex AI Agent Engine    │
                        │ ┌──────────────────────┐ │
                        │ │    Orchestrator       │ │
                        │ │   (Gemini Flash)      │ │
                        │ └──┬────┬────┬────┬─────┘ │
                        │    │    │    │    │        │
                        │ ┌──▼─┐┌─▼──┐┌▼──┐┌▼────┐  │
                        │ │ QV ││ PS ││RA ││ RPT │  │
                        │ └────┘└────┘└───┘└─────┘  │
                        └──────────┬────────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              │                    │                     │
     ┌────────▼───────┐  ┌────────▼────────┐  ┌────────▼───────┐
     │   BigQuery      │  │  Vertex AI      │  │  Cloud         │
     │  • inventory    │  │  Search         │  │  Storage       │
     │  • sales        │  │  • policies     │  │  • images      │
     │  • operations   │  │  • products     │  │  • documents   │
     │  • trajectories │  │                 │  │                │
     └────────────────┘  └─────────────────┘  └────────────────┘
```

**QV** = Quality Vision · **PS** = Policy Search · **RA** = Replenishment Advisor · **RPT** = Reporting

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Agent Framework** | Google ADK (Agent Development Kit) |
| **Models** | Gemini 2.0 Pro (vision, reasoning), Gemini 2.0 Flash (routing, search) |
| **Deployment** | Vertex AI Agent Engine (managed) |
| **RAG / Search** | Vertex AI Search (2 datastores: policies, products) |
| **Data Warehouse** | BigQuery (6 tables, partitioned + clustered) |
| **Object Storage** | Cloud Storage (3 buckets) |
| **Frontend** | Streamlit on Cloud Run |
| **CI/CD** | Cloud Build → Artifact Registry → Cloud Run |
| **Monitoring** | Cloud Logging, Cloud Trace, BigQuery trajectory log, Looker Studio |
| **Language** | Python 3.11+ |

---

## 📁 Project Structure

```
freshops-ai/
├── app/
│   ├── agent.py                    # Root orchestrator (ADK entry point)
│   ├── agents/
│   │   ├── quality_vision.py       # Multimodal produce assessment
│   │   ├── policy_search.py        # RAG-powered policy lookup
│   │   ├── replenishment.py        # Smart order recommendations
│   │   └── reporting.py            # Operational analytics
│   ├── tools/
│   │   ├── bigquery_tools.py       # 7 BigQuery data access tools
│   │   ├── markdown_tools.py       # Pricing & markdown actions
│   │   ├── weather_tools.py        # Weather-driven demand signals
│   │   └── reporting_tools.py      # Report formatting utilities
│   ├── callbacks/
│   │   ├── logging_callbacks.py    # Structured logging + trajectory tracking
│   │   └── guardrails.py           # Input/output safety validation
│   ├── config/
│   │   ├── settings.py             # Environment-based configuration
│   │   ├── prompts.py              # All agent system prompts
│   │   └── schemas.py              # Pydantic data models
│   └── data/                       # Seed data + sample documents
├── scripts/
│   ├── setup_gcp_apis.py           # Enable APIs + create service account
│   ├── setup_bigquery.py           # Create datasets + tables
│   ├── setup_cloud_storage.py      # Create buckets + upload docs
│   ├── setup_vertex_ai_search.py   # Create AI Search datastores
│   ├── generate_synthetic_data.py  # Generate realistic retail data
│   ├── validate_phase1.py          # Verify infrastructure
│   └── deploy_agent_engine.py      # Deploy to Agent Engine
├── frontend/
│   ├── app.py                      # Streamlit application
│   ├── components/                 # Chat, image upload, dashboard
│   └── Dockerfile                  # Cloud Run container
├── tests/
│   ├── unit/                       # Tool + agent config tests
│   ├── integration/                # End-to-end agent flow tests
│   └── eval/                       # Evaluation harness + test cases
└── infra/
    ├── bigquery/schemas.sql        # Reference SQL schemas
    └── cloud_run/cloudbuild.yaml   # CI/CD pipeline
```

---

## 🚀 Quick Start

### Prerequisites

- GCP project with billing enabled
- `gcloud` CLI authenticated (`gcloud auth login`)
- Python 3.11+
- `pip install -e .`

### 1. Configure

```bash
cp .env.example .env
# Edit .env with your GCP_PROJECT_ID
```

### 2. Set Up Infrastructure

```bash
make phase1    # Enables APIs, creates BigQuery tables, GCS buckets,
               # loads synthetic data, sets up AI Search datastores
```

### 3. Run Locally

```bash
make run-local    # Starts ADK dev UI at http://localhost:8000
```

### 4. Run Tests

```bash
make test         # Unit + integration tests
make test-eval    # Agent evaluation suite
```

### 5. Deploy to Production

```bash
make deploy            # Deploy agent to Vertex AI Agent Engine
make deploy-frontend   # Deploy Streamlit UI to Cloud Run
```

---

## 🔄 Agent Trajectory Example

When an associate sends: *"Here's a photo of the banana shelf, anything need reducing?"*

```
1. 📥 Request → Orchestrator (Gemini Flash)
   └─ Classifies: IMAGE + QUALITY → delegates to Quality Vision Agent

2. 📸 Quality Vision Agent (Gemini Pro)
   ├─ Analyzes image → identifies bananas (browning), strawberries (good), avocados (2 overripe)
   ├─ Calls: get_markdown_rules("fruit") → returns tier: 2 days = 30%
   ├─ Calls: log_quality_assessment({items: [...]}) → writes to BigQuery
   ├─ Calls: trigger_markdown("bananas", 30%) → returns MD-20250408...
   └─ Composes response with specific actions

3. 📤 Response → User
   "The bananas are past their best — I've flagged them for 30% markdown.
    Strawberries look great. Two avocados should be pulled. Logged & done."

4. 📊 Logged:
   ├─ Cloud Logging: structured event logs
   ├─ Cloud Trace: latency per hop
   ├─ BigQuery: quality_assessments table updated
   └─ BigQuery: agent_trajectory_log captures full decision path
```

---

## 📊 Monitoring & Observability

| Component | What It Tracks |
|---|---|
| **Cloud Logging** | Structured logs from every agent interaction via lifecycle callbacks |
| **Cloud Trace** | Distributed tracing across orchestrator → sub-agents → tools |
| **BigQuery `agent_trajectory_log`** | Full audit trail: routing decisions, tool calls, latency, token counts |
| **Looker Studio** | Dashboards for waste reduction, markdown efficiency, agent usage patterns |

---

## 🧪 Testing Strategy

| Test Type | Location | What It Validates |
|---|---|---|
| **Unit Tests** | `tests/unit/` | Individual tools, guardrails, agent configuration |
| **Integration Tests** | `tests/integration/` | End-to-end agent flows with ADK Runner |
| **Evaluation Suite** | `tests/eval/` | 12 test cases: routing accuracy, policy correctness, guardrails |

```bash
pytest tests/unit/ -v          # Fast, no GCP needed
pytest tests/integration/ -v   # Needs GCP credentials
python tests/eval/run_eval.py  # Full agent evaluation
```

---

## 📖 Key Design Decisions

| Decision | Rationale |
|---|---|
| **Gemini Pro for Vision + Replenishment** | Complex reasoning requires stronger model |
| **Gemini Flash for Orchestrator + Search + Reporting** | Speed-critical; search/grounding does heavy lifting |
| **Vertex AI Search over custom RAG** | Managed indexing, chunking, ranking — no vector DB to maintain |
| **ADK multi-agent delegation** | Model-driven routing (no hardcoded if/else), clean separation of concerns |
| **BigQuery trajectory logging** | Full auditability of agent decisions for compliance and debugging |
| **Guardrail callbacks** | Prevent price manipulation, unsafe operations before they reach the model |

---

## 📝 License

Portfolio / demonstration project. Built to showcase production-grade AI engineering on GCP.
