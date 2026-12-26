"""Seed definitions for verified Learning Resources with exact playlists, videos, and study scopes."""

import re
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

KNOWN_VALID_HOSTS = {
    "docs.python.org",
    "www.youtube.com",
    "youtube.com",
    "fastapi.tiangolo.com",
    "www.udemy.com",
    "udemy.com",
    "www.kaggle.com",
    "kaggle.com",
    "pytorch.org",
    "huggingface.co",
    "docs.langchain.com",
    "modelcontextprotocol.io",
    "takeuforward.org",
    "neetcode.io",
    "leetcode.com",
    "github.com",
    "spring.io",
    "www.postgresql.org",
    "developer.mozilla.org",
    "react.dev",
    "nextjs.org",
    "docs.getdbt.com",
    "spark.apache.org",
    "airflow.apache.org",
    "docs.docker.com",
    "kubernetes.io",
    "developer.hashicorp.com",
    "refactoring.guru",
    "developer.android.com",
    "reactnative.dev",
    "owasp.org",
    "portswigger.net",
    "cheatsheetseries.owasp.org",
    "playwright.dev",
    "docs.pytest.org",
    "grafana.com",
    "en.cppreference.com",
    "www.freertos.org",
    "www.techinterviewhandbook.org",
    "docs.pydantic.dev",
    "sqlbolt.com",
    "docs.sqlalchemy.org",
    "redis.io",
    "docs.celeryq.dev",
    "kafka.apache.org",
    "martinfowler.com",
    "opentelemetry.io",
}


def validate_resource_url(url: str) -> Tuple[bool, str]:
    """Validate URL syntax and verify against known authoritative domains."""
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False, "Malformed URL"

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False, "URL must start with http:// or https:// and include a host"

    host = parsed.netloc.lower().split(":")[0]
    if not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", host):
        return False, "Invalid hostname format"

    if host in KNOWN_VALID_HOSTS:
        return True, "Verified source domain"

    return False, "Valid URL syntax; external domain pending manual verification"


SEED_RESOURCES: List[Dict[str, Any]] = [
    # Phase 1: Python & Backend Engineering
    {
        "phase_number": 1,
        "title": "Official Python 3 Tutorial (Chapters 3–9)",
        "url": "https://docs.python.org/3/tutorial/",
        "platform": "Python Docs",
        "resource_type": "Documentation",
        "notes": "Study Chapters 3–9 (Lists, Dicts, Modules, Errors, Classes). Skim Ch 10–12 stdlib tour; skip Ch 14+ C-extension intro.",
    },
    {
        "phase_number": 1,
        "title": "Corey Schafer — Python Programming Beginner Tutorials (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PL-osiE80TeTskrapNbzXhwoFUiLCjGgY7",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch Ep 1–9 (Variables, Collections, Conditionals, Loops, Functions, Modules) + OOP Ep 1–6 & Decorators/Generators. Skip Tkinter/legacy setup videos.",
    },
    {
        "phase_number": 1,
        "title": "Programming with Mosh — Python Full Course for Beginners (Video)",
        "url": "https://www.youtube.com/watch?v=_uQrJ0TkZlc",
        "platform": "YouTube",
        "resource_type": "YouTube video",
        "notes": "Watch 0:00:00–3:45:00 (Syntax, Loops, Data Structures, Functions, Exceptions, OOP, Packages). Skip 3:55:00+ Excel/Django projects.",
    },
    {
        "phase_number": 1,
        "title": "FastAPI Official User Guide & Tutorial",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "platform": "FastAPI Docs",
        "resource_type": "Documentation",
        "notes": "Complete sections: First Steps → Path/Query/Body → Pydantic Models → Dependencies → Security (OAuth2/JWT) → SQL Databases.",
    },
    {
        "phase_number": 1,
        "title": "BugBytes — FastAPI Fundamentals (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PL-2EBeDYMIbTJrr9qaedn3K_5oe0l4krY",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch all core episodes (1–8) covering FastAPI routing, Pydantic v2 schemas, Dependency Injection, and database CRUD.",
    },
    {
        "phase_number": 1,
        "title": "freeCodeCamp — Python API Development Comprehensive Course (19h)",
        "url": "https://www.youtube.com/watch?v=0sOvCWFmrtA",
        "platform": "YouTube",
        "resource_type": "YouTube video",
        "notes": "Focus on 0:00–9:30 (FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic, JWT Auth) and Pytest + Docker sections (~14:30–17:30); skip manual Ubuntu VM deploy if using Docker/Render.",
    },
    # Phase 2: Math, Data Science & ML
    {
        "phase_number": 2,
        "title": "Complete A.I. & Machine Learning, Data Science Bootcamp (Udemy)",
        "url": "https://www.udemy.com/course/complete-machine-learning-and-data-science-zero-to-mastery/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Focus on Sections 5–12 (Pandas, NumPy, Matplotlib, Scikit-learn, Classification/Regression, Hyperparameter Tuning, Heart Disease/Bulldozer projects). Skip TensorFlow intro (use PyTorch in Phase 3).",
    },
    {
        "phase_number": 2,
        "title": "Krish Naik — Complete Machine Learning Playlist",
        "url": "https://www.youtube.com/playlist?list=PLZoTAELRMXVPjaAzURB77Kz0YXxj65tYz",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Study EDA, Feature Engineering, Linear/Logistic Regression, Decision Trees, Random Forests, Cross-Validation & K-Means lectures; skip repetitive Q&A livestreams.",
    },
    {
        "phase_number": 2,
        "title": "StatQuest — Machine Learning Full Playlist",
        "url": "https://www.youtube.com/playlist?list=PLblh5JKOoLUICTaGLRoHQDuF_7q2GfuJF",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch core ~20 conceptual videos: Bias/Variance, Cross-Validation, Confusion Matrix, ROC/AUC, Linear & Logistic Regression, Regularization (Ridge/Lasso), Decision Trees, Random Forests, K-Means.",
    },
    {
        "phase_number": 2,
        "title": "Codebasics — Machine Learning Tutorial Python (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLeo1K3hjS3uvCeTYTeyfe0-rN5r8zn9rw",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Complete Videos 1–16 (Regression, One-Hot Encoding, Train/Test Split, Logistic Regression, Decision Tree, Random Forest, K-Fold CV, K-Means, GridSearchCV).",
    },
    {
        "phase_number": 2,
        "title": "3Blue1Brown — Essence of Linear Algebra (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch Chapters 1–10 (Vectors, Linear Transformations, Matrix Multiplication, Dot Products, Eigenvalues/Eigenvectors). Chapters 11–16 are optional.",
    },
    {
        "phase_number": 2,
        "title": "Kaggle Learn Micro-Courses (Pandas & ML)",
        "url": "https://www.kaggle.com/learn",
        "platform": "Kaggle",
        "resource_type": "Practice assignment",
        "notes": "Complete 4 focused micro-courses (~3h each): Pandas, Data Cleaning, Intro to Machine Learning, and Intermediate Machine Learning.",
    },
    # Phase 3: Deep Learning & PyTorch
    {
        "phase_number": 3,
        "title": "PyTorch for Deep Learning Bootcamp (Udemy)",
        "url": "https://www.udemy.com/course/pytorch-for-deep-learning/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Complete Sections 1–7 (Tensors, PyTorch Workflow, Classification, CNN Computer Vision, Custom Datasets, Modular Code). Sections 8–9 optional Transfer Learning & Paper Replication.",
    },
    {
        "phase_number": 3,
        "title": "Official PyTorch Tutorials — Learn the Basics & Transfer Learning",
        "url": "https://pytorch.org/tutorials/",
        "platform": "PyTorch",
        "resource_type": "Documentation",
        "notes": "Follow 'Learn the Basics' (7 sections: Tensors, Datasets/DataLoaders, Transforms, Build Model, Autograd, Optimization) plus Transfer Learning for Vision.",
    },
    {
        "phase_number": 3,
        "title": "Andrej Karpathy — Neural Networks: Zero to Hero (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Phase 3: Watch Ep 1 (micrograd/backprop) & Ep 2–4 (makemore, MLP, BatchNorm/Activations). Save Ep 7 (GPT from scratch) & Ep 8 (Tokenizer) for Phase 4.",
    },
    {
        "phase_number": 3,
        "title": "freeCodeCamp — PyTorch for Deep Learning Full Course (25h)",
        "url": "https://www.youtube.com/watch?v=GIsg-ZUy0MY",
        "platform": "YouTube",
        "resource_type": "YouTube video",
        "notes": "Watch 0:00:00–14:30:00 (PyTorch Fundamentals, Workflow, Neural Net Classification, CNN Computer Vision). Later hours cover Custom Datasets & Deployment.",
    },
    {
        "phase_number": 3,
        "title": "3Blue1Brown — Neural Networks & Attention (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch Chapters 1–4 (Perceptrons, Gradient Descent, Backprop) for Phase 3; Chapters 5–7 (Transformers & Attention) bridge directly into Phase 4.",
    },
    # Phase 4: Generative AI & LLM Engineering
    {
        "phase_number": 4,
        "title": "Full Stack Generative and Agentic AI with Python (Udemy)",
        "url": "https://www.udemy.com/course/full-stack-ai-with-python/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Complete Python/Pydantic refresh, Prompt Engineering, Structured Outputs, Tool Calling, and LangChain foundations first; continue RAG/Agents sections in Phases 5–6.",
    },
    {
        "phase_number": 4,
        "title": "Hugging Face Learn Courses (LLM Course Ch 1–4)",
        "url": "https://huggingface.co/learn",
        "platform": "Hugging Face",
        "resource_type": "Documentation",
        "notes": "Complete Hugging Face LLM Course Chapters 1–4 (Transformer architecture, Tokenizers, Using Pipelines & Fine-tuning basics).",
    },
    {
        "phase_number": 4,
        "title": "DeepLearning.AI — Generative AI Intuition (Andrew Ng)",
        "url": "https://www.youtube.com/watch?v=JPcx9qHzzgk",
        "platform": "YouTube",
        "resource_type": "YouTube video",
        "notes": "Watch core Generative AI intuition segments on how LLMs predict tokens, prompt engineering best practices, and real business use-cases.",
    },
    {
        "phase_number": 4,
        "title": "Krish Naik — Updated LangChain & GenAI Playlist",
        "url": "https://www.youtube.com/playlist?list=PLZoTAELRMXVOQPRG7VAuHL--y97opD5GQ",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Phase 4: Watch Videos 1–6 (LLM APIs, Prompt Templates, Structured Outputs, LCEL). Phase 5: Continue with Document Loaders, Splitters, FAISS/Chroma RAG videos.",
    },
    # Phase 5: RAG Engineering
    {
        "phase_number": 5,
        "title": "LangChain Python Docs — RAG & Vector Stores",
        "url": "https://docs.langchain.com/",
        "platform": "LangChain",
        "resource_type": "Documentation",
        "notes": "Study 'Build a Retrieval Augmented Generation (RAG) App', Document Loaders (PDF), RecursiveCharacterTextSplitter, Vector Stores (FAISS/Chroma/pgvector), and Hybrid/Reranking guides.",
    },
    # Phase 6: AI Agents & Agentic AI
    {
        "phase_number": 6,
        "title": "AI Agents Bootcamp: LangChain, LangGraph, RAG & MCP (Udemy)",
        "url": "https://www.udemy.com/course/ai-agents-bootcamp-build-with-langchain-rag-langflow-gpt/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Focus on StateGraph workflows, Conditional Routing, Tool Calling, Agent Memory, MCP server integration, and Human-in-the-Loop patterns.",
    },
    {
        "phase_number": 6,
        "title": "LangGraph Official Python Documentation",
        "url": "https://docs.langchain.com/oss/python/langgraph/overview",
        "platform": "LangGraph",
        "resource_type": "Documentation",
        "notes": "Work through Quickstart, Persistence/Checkpointers, Human-in-the-Loop interrupts, Subgraphs, and Supervisor Multi-Agent patterns.",
    },
    {
        "phase_number": 6,
        "title": "Model Context Protocol (MCP) Docs — Server & Client Quickstart",
        "url": "https://modelcontextprotocol.io/",
        "platform": "MCP",
        "resource_type": "Documentation",
        "notes": "Read Core Architecture + Build an MCP Server/Client in Python to expose structured tools cleanly.",
    },
    {
        "phase_number": 6,
        "title": "LangChain Official — LangGraph Python Playlist",
        "url": "https://www.youtube.com/playlist?list=PLfaIDFEXuae16n2TWUkKq5PgJ0w6Pkwtg",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch Videos 1–12 covering StateGraph, Memory/Persistence, Tool Nodes, Streaming, Human-in-the-Loop, and Research Agent design.",
    },
    # Phase 7: Production AI Engineering
    {
        "phase_number": 7,
        "title": "Docker Official Getting Started Guide",
        "url": "https://docs.docker.com/get-started/",
        "platform": "Docker",
        "resource_type": "Documentation",
        "notes": "Complete Containerize an App, Compose multi-container stacks, and multi-stage image optimization.",
    },
    {
        "phase_number": 7,
        "title": "Redis Caching & Rate Limiting Docs",
        "url": "https://redis.io/docs/latest/",
        "platform": "Redis",
        "resource_type": "Documentation",
        "notes": "Study String/Hash/Sorted Set structures, TTL eviction policies, cache-aside pattern, and rate limiting.",
    },
    {
        "phase_number": 7,
        "title": "Celery Distributed Task Queue Docs",
        "url": "https://docs.celeryq.dev/en/stable/",
        "platform": "Celery",
        "resource_type": "Documentation",
        "notes": "Learn async worker configuration, retry/backoff policies, idempotency, and beat scheduled tasks.",
    },
    {
        "phase_number": 7,
        "title": "OpenTelemetry Python Observability Docs",
        "url": "https://opentelemetry.io/docs/languages/python/",
        "platform": "OpenTelemetry",
        "resource_type": "Documentation",
        "notes": "Instrument FastAPI + LLM spans, latency traces, token/cost attributes, and metrics exports.",
    },
    # DSA Resources (phase_number None -> cross-cutting DSA)
    {
        "phase_number": None,
        "title": "Striver's A2Z DSA Course Sheet (Complete 450+ Sheet)",
        "url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2",
        "platform": "takeUforward",
        "resource_type": "Practice assignment",
        "notes": "Follow Steps 1–16 sequentially; skip competitive-only Step 17–18 edge modules until interview core (Arrays → Graphs/DP) reaches >75%.",
    },
    {
        "phase_number": None,
        "title": "NeetCode Practice Problems (NeetCode 150)",
        "url": "https://neetcode.io/practice",
        "platform": "NeetCode",
        "resource_type": "Practice assignment",
        "notes": "Solve Blind 75 first for breadth across patterns, then finish remaining NeetCode 150 Medium/Hard picks in Java.",
    },
    {
        "phase_number": None,
        "title": "NeetCode Visual DSA Roadmap",
        "url": "https://neetcode.io/roadmap",
        "platform": "NeetCode",
        "resource_type": "Documentation",
        "notes": "Use as your topic unlock tree: Arrays & Hashing → Two Pointers/Stack → Binary Search/Sliding Window/Linked List → Trees → Graphs/DP.",
    },
    {
        "phase_number": None,
        "title": "LeetCode Problemset (Java Practice)",
        "url": "https://leetcode.com/problemset/",
        "platform": "LeetCode",
        "resource_type": "LeetCode problem",
        "notes": "Target 2 problems/day in Java: write brute force time/space complexity first, then optimize before checking video solutions.",
    },
    {
        "phase_number": None,
        "title": "Striver — Graph Series Full Playlist (56 Videos)",
        "url": "https://www.youtube.com/playlist?list=PLgUwDviBIf0oE3gA41TKO2H5bHpPd7fzn",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Must watch G-1 to G-28 (BFS/DFS, Cycle Detection, Topo Sort, Shortest Path, Dijkstra) and G-45 to G-47 (MST/DSU); skip Tarjan/Kosaraju initially.",
    },
    {
        "phase_number": None,
        "title": "Striver — Dynamic Programming Playlist (56 Videos)",
        "url": "https://www.youtube.com/playlist?list=PLgUwDviBIf0qUlt5H_kiKYaNSqJ81PMMY",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch DP-1 to DP-30 in sequence (1D, Grids, Subsequences, Knapsack, Strings); cover DP-35+ (Stocks/LIS/MCM) after mastering first 30.",
    },
    {
        "phase_number": None,
        "title": "Kunal Kushwaha — Java + DSA + Interview Prep Playlist",
        "url": "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Start at Video 12 (Arrays/Binary Search/Sorting → Recursion/Backtracking → OOP → Linked Lists → Stacks/Queues → Trees); skip Videos 1–11 if you already know Java basics.",
    },
    {
        "phase_number": None,
        "title": "NeetCode — Blind 75 Video Solutions Playlist",
        "url": "https://www.youtube.com/playlist?list=PLot-Xpze53ldVwtstag2TL4HQhAnC8ATf",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Watch only after a 20-minute solo attempt per problem; focus on the 5-minute drawing/intuition before translating Python pseudocode to Java.",
    },
]

# Legacy @channel URLs replaced by exact verified playlists/videos so existing DB rows upgrade safely.
UPGRADED_RESOURCE_URLS: Dict[str, Dict[str, str]] = {
    "https://www.youtube.com/@coreyms": {
        "title": "Corey Schafer — Python Programming Beginner Tutorials (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PL-osiE80TeTskrapNbzXhwoFUiLCjGgY7",
        "notes": "Watch Ep 1–9 (Variables, Collections, Conditionals, Loops, Functions, Modules) + OOP Ep 1–6 & Decorators/Generators. Skip Tkinter/legacy setup videos.",
    },
    "https://www.youtube.com/@programmingwithmosh": {
        "title": "Programming with Mosh — Python Full Course for Beginners (Video)",
        "url": "https://www.youtube.com/watch?v=_uQrJ0TkZlc",
        "notes": "Watch 0:00:00–3:45:00 (Syntax, Loops, Data Structures, Functions, Exceptions, OOP, Packages). Skip 3:55:00+ Excel/Django projects.",
    },
    "https://www.youtube.com/@BugBytes": {
        "title": "BugBytes — FastAPI Fundamentals (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PL-2EBeDYMIbTJrr9qaedn3K_5oe0l4krY",
        "notes": "Watch all core episodes (1–8) covering FastAPI routing, Pydantic v2 schemas, Dependency Injection, and database CRUD.",
    },
    "https://www.youtube.com/@freecodecamp": {
        "title": "freeCodeCamp — Python API Development Comprehensive Course (19h)",
        "url": "https://www.youtube.com/watch?v=0sOvCWFmrtA",
        "notes": "Focus on 0:00–9:30 (FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic, JWT Auth) and Pytest + Docker sections (~14:30–17:30); skip manual Ubuntu VM deploy if using Docker/Render.",
    },
    "https://www.youtube.com/@krishnaik06": {
        "title": "Krish Naik — Complete Machine Learning Playlist",
        "url": "https://www.youtube.com/playlist?list=PLZoTAELRMXVPjaAzURB77Kz0YXxj65tYz",
        "notes": "Study EDA, Feature Engineering, Linear/Logistic Regression, Decision Trees, Random Forests, Cross-Validation & K-Means lectures; skip repetitive Q&A livestreams.",
    },
    "https://www.youtube.com/@statquest": {
        "title": "StatQuest — Machine Learning Full Playlist",
        "url": "https://www.youtube.com/playlist?list=PLblh5JKOoLUICTaGLRoHQDuF_7q2GfuJF",
        "notes": "Watch core ~20 conceptual videos: Bias/Variance, Cross-Validation, Confusion Matrix, ROC/AUC, Linear & Logistic Regression, Regularization (Ridge/Lasso), Decision Trees, Random Forests, K-Means.",
    },
    "https://www.youtube.com/@codebasics": {
        "title": "Codebasics — Machine Learning Tutorial Python (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLeo1K3hjS3uvCeTYTeyfe0-rN5r8zn9rw",
        "notes": "Complete Videos 1–16 (Regression, One-Hot Encoding, Train/Test Split, Logistic Regression, Decision Tree, Random Forest, K-Fold CV, K-Means, GridSearchCV).",
    },
    "https://www.youtube.com/@3blue1brown": {
        "title": "3Blue1Brown — Essence of Linear Algebra (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab",
        "notes": "Watch Chapters 1–10 (Vectors, Linear Transformations, Matrix Multiplication, Dot Products, Eigenvalues/Eigenvectors). Chapters 11–16 are optional.",
    },
    "https://www.youtube.com/@AndrejKarpathy": {
        "title": "Andrej Karpathy — Neural Networks: Zero to Hero (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ",
        "notes": "Phase 3: Watch Ep 1 (micrograd/backprop) & Ep 2–4 (makemore, MLP, BatchNorm/Activations). Save Ep 7 (GPT from scratch) & Ep 8 (Tokenizer) for Phase 4.",
    },
    "https://www.youtube.com/@DeepLearningAI": {
        "title": "DeepLearning.AI — Generative AI Intuition (Andrew Ng)",
        "url": "https://www.youtube.com/watch?v=JPcx9qHzzgk",
        "notes": "Watch core Generative AI intuition segments on how LLMs predict tokens, prompt engineering best practices, and real business use-cases.",
    },
    "https://www.youtube.com/@LangChain": {
        "title": "LangChain Official — LangGraph Python Playlist",
        "url": "https://www.youtube.com/playlist?list=PLfaIDFEXuae16n2TWUkKq5PgJ0w6Pkwtg",
        "notes": "Watch Videos 1–12 covering StateGraph, Memory/Persistence, Tool Nodes, Streaming, Human-in-the-Loop, and Research Agent design.",
    },
    "https://www.youtube.com/@takeUforward": {
        "title": "Striver — Graph Series Full Playlist (56 Videos)",
        "url": "https://www.youtube.com/playlist?list=PLgUwDviBIf0oE3gA41TKO2H5bHpPd7fzn",
        "notes": "Must watch G-1 to G-28 (BFS/DFS, Cycle Detection, Topo Sort, Shortest Path, Dijkstra) and G-45 to G-47 (MST/DSU); skip Tarjan/Kosaraju initially.",
    },
    "https://www.youtube.com/@KunalKushwaha": {
        "title": "Kunal Kushwaha — Java + DSA + Interview Prep Playlist",
        "url": "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ",
        "notes": "Start at Video 12 (Arrays/Binary Search/Sorting → Recursion/Backtracking → OOP → Linked Lists → Stacks/Queues → Trees); skip Videos 1–11 if you already know Java basics.",
    },
    "https://www.youtube.com/@NeetCode": {
        "title": "NeetCode — Blind 75 Video Solutions Playlist",
        "url": "https://www.youtube.com/playlist?list=PLot-Xpze53ldVwtstag2TL4HQhAnC8ATf",
        "notes": "Watch only after a 20-minute solo attempt per problem; focus on the 5-minute drawing/intuition before translating Python pseudocode to Java.",
    },
    "https://www.youtube.com/@amigoscode": {
        "title": "Amigoscode — Spring Boot Full Course (Video)",
        "url": "https://www.youtube.com/watch?v=Cw0J6jYJtzw",
        "notes": "Watch Controllers, Spring Data JPA, Postgres setup, Validation & Exception Handling (first ~2.5 hours); skip frontend client setup if focusing strictly on Backend.",
    },
    "https://www.youtube.com/@hnasr": {
        "title": "Hussein Nasser — Backend Engineering (Beginner Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLQnljOFTspQUNnO4p00ua_C5mKTfldiYT",
        "notes": "Watch core episodes on Database Indexing, ACID Transactions, HTTP/1.1 vs HTTP/2, TLS, Reverse Proxies, and WebSockets (~15 videos).",
    },
    "https://www.youtube.com/@ByteByteGo": {
        "title": "ByteByteGo — System Design Interview Playlist",
        "url": "https://www.youtube.com/playlist?list=PLCRMIe5FDPseVvwzRiCQBmNOVUIZSSkP8",
        "notes": "Watch Videos 1–12 covering Rate Limiter, Consistent Hashing, Key-Value Store, URL Shortener, News Feed, and Notification System.",
    },
    "https://www.youtube.com/@t3dotgg": {
        "title": "Theo (t3.gg) — Next.js App Router Deep Review",
        "url": "https://www.youtube.com/watch?v=zsa9Ey9INEg",
        "notes": "Watch full breakdown of App Router Server Components, Client boundaries, caching pitfalls, and production trade-offs.",
    },
    "https://www.youtube.com/@WebDevSimplified": {
        "title": "Web Dev Simplified — React Hooks Playlist",
        "url": "https://www.youtube.com/playlist?list=PLZlA0Gpn_vH8EtggFGERCwMY5u5hOjf-h",
        "notes": "Watch Videos 1–6 (useState, useEffect, useContext, useRef, useMemo/useCallback, custom hooks) — ~90 minutes total.",
    },
    "https://www.youtube.com/@eczachly_": {
        "title": "Zach Wilson — Free 6-Week Data Engineering Bootcamp (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLwUdL9DpGWU0lhwp3WCxRsb1385KFTLYE",
        "notes": "Watch Week 1–3 (Dimensional Modeling, Fact Data Modeling, Apache Spark fundamentals); later guest sessions are optional.",
    },
    "https://www.youtube.com/@SeattleDataGuy": {
        "title": "Seattle Data Guy — Data Engineering Bootcamp Playlist",
        "url": "https://www.youtube.com/playlist?list=PLXRKPZRrlvE6chKJl5jxcZHIeCOPl_bfz",
        "notes": "Watch Videos 1–8 covering Data Engineering Roadmap, SQL modeling, ETL/ELT pipelines, and Airflow basics.",
    },
    "https://www.youtube.com/@TechWorldwithNana": {
        "title": "TechWorld with Nana — Docker Full Course (3h)",
        "url": "https://www.youtube.com/watch?v=3c-iBn73dDE",
        "notes": "Watch 0:00–2:15 (Images, Containers, Dockerfile, Docker Compose, Volumes, Networks); skip private registry Nexus demo.",
    },
    "https://www.youtube.com/@gkcs": {
        "title": "Gaurav Sen — System Design Playlist",
        "url": "https://www.youtube.com/playlist?list=PLMCXHnjXnTnvo6alSjVkgxV-VH6EPyvoX",
        "notes": "Watch Videos 1–18 (Load Balancing, Consistent Hashing, Sharding, CAP Theorem, WhatsApp/Instagram/Uber HLD case studies).",
    },
    "https://www.youtube.com/@ConceptandCoding": {
        "title": "Concept && Coding (Shrayansh) — Low Level Design Playlist",
        "url": "https://www.youtube.com/playlist?list=PL6W8uoQQ2c61X_9e6Net0WdYZidm7zooW",
        "notes": "Watch SOLID Principles (Ep 1), Strategy/Observer/Decorator/Factory Patterns (Ep 2–5), and 5 LLD Case Studies (Parking Lot, Elevator, Splitwise, BookMyShow).",
    },
    "https://www.youtube.com/@PhilippLackner": {
        "title": "Philipp Lackner — Jetpack Compose Beginner Playlist",
        "url": "https://www.youtube.com/playlist?list=PLQkwcJG4YTCSpJ2NLhDTHhi6XBNfk9WiC",
        "notes": "Complete Parts 1–12 (State, Rows/Columns, LazyColumn, Effects, Navigation Compose) before moving to Clean Architecture.",
    },
    "https://www.youtube.com/@LiveOverflow": {
        "title": "LiveOverflow — Binary Exploitation & Security Course (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLhixgUqwRTjxglIswKp9mpkfPNfHkzyeN",
        "notes": "Watch bin 0x00–0x12 (Linux fundamentals, ELF binaries, Stack/Buffer Overflows, Format Strings) alongside GDB practice.",
    },
    "https://www.youtube.com/@AutomationStepByStep": {
        "title": "Automation Step by Step — Playwright Beginner Tutorials (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLhW3qG5bs-L9sJKoT1LC5grGT77sfW0Z8",
        "notes": "Complete Tutorials 1–15 (Install, First Test, Locators, Assertions, Trace Viewer, Page Object Model).",
    },
    "https://www.youtube.com/@JacobSorber": {
        "title": "Jacob Sorber — Beginner C & Pointers Playlist",
        "url": "https://www.youtube.com/playlist?list=PL9IEJIKnBJjG5H0ylFAzpzs9gSmW_eICB",
        "notes": "Focus on Pointers, Pointer Arithmetic, Arrays/Strings, Structs, and Dynamic Memory (`malloc`/`free`) lessons (first ~15 videos).",
    },
    "https://www.youtube.com/@JeffSu": {
        "title": "Jeff Su — Common Behavioral Interview Questions (Playlist)",
        "url": "https://www.youtube.com/playlist?list=PLo-kPya_Ww2wLc0USlqpuN_OAtJjc6qoP",
        "notes": "Watch Videos 1–6 (Tell Me About Yourself, STAR/CARL behavioral structure, Strengths/Weaknesses, Conflict Resolution).",
    },
}
