"""Seed definitions for the 7 practical AI Engineering & Backend Projects."""

from typing import Any, Dict, List

SEED_PROJECTS: List[Dict[str, Any]] = [
    {
        "phase_number": 1,
        "title": "FastAPI Backend Application",
        "description": "Complete FastAPI backend with JWT authentication, PostgreSQL, SQLAlchemy 2.0, CRUD operations, Pydantic v2 validation, and Docker.",
        "tech_stack": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Alembic", "Docker"],
        "status": "To Do",
        "milestones": [
            "Database schema & Alembic migrations",
            "JWT auth & role-protected CRUD endpoints",
            "Docker Compose + automated pytest suite",
        ],
        "tasks": [
            ("Set up FastAPI project & Pydantic settings", "Backlog"),
            ("Implement PostgreSQL models & Alembic migrations", "Backlog"),
            ("Add JWT registration, login & Bearer auth guards", "Backlog"),
            ("Write integration tests and Dockerfile", "Backlog"),
        ],
    },
    {
        "phase_number": 2,
        "title": "Customer Churn Prediction",
        "description": "End-to-end customer churn prediction pipeline using Scikit-learn preprocessing, cross-validation, hyperparameter tuning, and FastAPI inference.",
        "tech_stack": ["Python", "Pandas", "Scikit-learn", "FastAPI", "Matplotlib"],
        "status": "Backlog",
        "milestones": [
            "Exploratory data analysis & feature engineering",
            "Cross-validated Random Forest / Logistic Regression",
            "FastAPI prediction endpoint with schema validation",
        ],
        "tasks": [
            ("Perform EDA and identify key churn drivers", "Backlog"),
            ("Build sklearn ColumnTransformer + Pipeline", "Backlog"),
            ("Tune hyperparameters & log PR-AUC / F1 metrics", "Backlog"),
            ("Expose /predict endpoint in FastAPI", "Backlog"),
        ],
    },
    {
        "phase_number": 3,
        "title": "PyTorch Image Classification",
        "description": "Image classification application built with PyTorch Datasets, DataLoaders, CNN / transfer learning, and FastAPI inference API.",
        "tech_stack": ["Python", "PyTorch", "Torchvision", "FastAPI", "Docker"],
        "status": "Backlog",
        "milestones": [
            "Dataset augmentation & DataLoader pipeline",
            "CNN training loop & validation accuracy tracking",
            "Inference endpoint serving model predictions",
        ],
        "tasks": [
            ("Implement custom Dataset and image transforms", "Backlog"),
            ("Train baseline CNN and ResNet fine-tune", "Backlog"),
            ("Export weights and build FastAPI upload endpoint", "Backlog"),
        ],
    },
    {
        "phase_number": 4,
        "title": "AI Personal Assistant",
        "description": "FastAPI-powered conversational AI assistant featuring system prompts, structured Pydantic outputs, function/tool calling, and streaming responses.",
        "tech_stack": ["Python", "FastAPI", "LLM APIs", "Pydantic", "LangChain"],
        "status": "Backlog",
        "milestones": [
            "Streaming SSE completion endpoint",
            "Structured JSON extraction with Pydantic",
            "Tool/function calling integration",
        ],
        "tasks": [
            ("Design system prompt templates & token budgeting", "Backlog"),
            ("Implement streaming LLM API client in FastAPI", "Backlog"),
            ("Add structured output validation & retry logic", "Backlog"),
            ("Implement 3 callable backend tools", "Backlog"),
        ],
    },
    {
        "phase_number": 5,
        "title": "Enterprise RAG Document Assistant",
        "description": "Enterprise PDF document question-answering system with chunking, embeddings, vector DB, hybrid search, reranking, source citations, and conversation history.",
        "tech_stack": ["Python", "FastAPI", "LangChain", "pgvector", "FAISS", "ChromaDB"],
        "status": "Backlog",
        "milestones": [
            "PDF upload, parsing & recursive chunking",
            "Vector DB ingestion & semantic/hybrid retrieval",
            "Grounded LLM responses with inline citations & history",
        ],
        "tasks": [
            ("Build PDF upload & layout-aware document loader", "Backlog"),
            ("Implement chunking & embedding generation pipeline", "Backlog"),
            ("Configure pgvector / ChromaDB vector store with metadata filters", "Backlog"),
            ("Add semantic + hybrid retrieval & reranking", "Backlog"),
            ("Return inline source citations & persist conversation history", "Backlog"),
        ],
    },
    {
        "phase_number": 6,
        "title": "LangGraph AI Research Agent",
        "description": "Stateful AI research agent built with LangGraph capable of planning, tool calling, web/doc research, summarization, and human-in-the-loop checkpoints.",
        "tech_stack": ["Python", "LangGraph", "MCP", "FastAPI", "Pydantic"],
        "status": "Backlog",
        "milestones": [
            "Typed StateGraph with conditional routing",
            "MCP tool integration & persistent memory",
            "Agent trajectory evaluation & tracing",
        ],
        "tasks": [
            ("Define typed agent state and planner/researcher nodes", "Backlog"),
            ("Add conditional tool-calling & retry edges", "Backlog"),
            ("Expose research tools via MCP server", "Backlog"),
            ("Add human-in-the-loop checkpoint and tracing", "Backlog"),
        ],
    },
    {
        "phase_number": 7,
        "title": "Production AI Application",
        "description": "Complete production-style RAG and AI agent deployment with Redis caching, Celery async workers, rate limiting, guardrails, structured logging, and CI/CD.",
        "tech_stack": ["FastAPI", "Next.js", "PostgreSQL", "Redis", "Celery", "Docker", "GitHub Actions"],
        "status": "Backlog",
        "milestones": [
            "Redis response cache & sliding-window rate limits",
            "Celery background ingestion & evaluation pipeline",
            "Guardrails, observability & GitHub Actions CI/CD",
        ],
        "tasks": [
            ("Add Redis caching & per-user rate limiting", "Backlog"),
            ("Move PDF ingestion to Celery background worker", "Backlog"),
            ("Implement input/output guardrails & structured logging", "Backlog"),
            ("Configure CI/CD workflow and Docker production stack", "Backlog"),
        ],
    },
]
