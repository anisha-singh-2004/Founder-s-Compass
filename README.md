# Founders Compass

Founders Compass is an AI assistant prototype for startup founders, with a focus on Indian startup, legal, compliance, funding, and business-building questions. The project combines a FastAPI backend, a Streamlit chat interface, retrieval-augmented generation assets, dataset preparation scripts, and model evaluation/training utilities.

## What is included

- `founders_chat_prototype/` - Chat application prototype with FastAPI backend, Streamlit frontend, authentication, conversation history, RAG indexers, and model adapters.
- `founders_dataset_pipeline/` - Data ingestion, cleaning, chunking, instruction-dataset creation, live RAG update, evaluation, and training scripts.
- `data/` - Source, cleaned, and final datasets used by the prototype and training pipeline.
- `models/` - Local model adapter/conversion files and Ollama modelfiles.
- `COMPREHENSIVE_PROJECT_REPORT_FINAL.md` and related reports - Project notes, evaluation summaries, and implementation documentation.

## Core capabilities

- Founder-focused chat experience backed by local or hosted LLM integrations.
- Retrieval over startup, legal, compliance, and business datasets.
- User registration, login, and conversation-history persistence.
- Dataset preparation for RAG and instruction tuning.
- Model comparison and evaluation utilities for fine-tuned versus base models.
- Scripts for incremental news/RAG updates.

## Project structure

```text
.
├── founders_chat_prototype/
│   ├── backend/          # FastAPI app, RAG indexing, agent graph, tests
│   ├── frontend/         # Streamlit UI
│   ├── database/         # SQLAlchemy models
│   ├── evaluation/       # Evaluation datasets and comparison scripts
│   ├── models/           # LLM and embedding adapters
│   └── utils/            # Shared configuration helpers
├── founders_dataset_pipeline/
│   ├── scripts/          # Data ingestion, preprocessing, RAG update, training helpers
│   ├── data_collection/  # Startup data collection scripts
│   ├── evaluation_reports/
│   └── instructions/
├── data/
│   ├── raw/
│   ├── cleaned/
│   ├── final/
│   └── news/
├── models/
└── tools/
```

## Quick start

Create and activate a Python environment, then install the backend and frontend dependencies:

```bash
cd founders_chat_prototype/backend
pip install -r requirements.txt

cd ../frontend
pip install -r requirements.txt
```

Start the backend:

```bash
cd founders_chat_prototype/backend
python run_backend.py
```

Start the Streamlit frontend in another terminal:

```bash
cd founders_chat_prototype/frontend
streamlit run app.py
```

The frontend expects the backend at `http://localhost:8000`.

## Dataset pipeline

Pipeline dependencies live in `founders_dataset_pipeline/requirements.txt`.

```bash
cd founders_dataset_pipeline
pip install -r requirements.txt
```

Common scripts are under `founders_dataset_pipeline/scripts/`, including ingestion, preprocessing, chunking, RAG index updates, NewsAPI integration, and local training helpers.

## Notes

- Local secrets, API keys, virtual environments, caches, generated databases, and large model artifacts are intentionally ignored by git.
- Some workflows expect external services or local models such as Ollama, Hugging Face, NewsAPI, or Groq depending on the selected configuration.
- See `QUICKSTART_ALL_THREE.md`, `UPDATED_PROJECT_REPORT.md`, and `COMPREHENSIVE_PROJECT_REPORT_FINAL.md` for additional project context.
