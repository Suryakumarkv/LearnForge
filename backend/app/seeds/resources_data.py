"""Seed definitions for all supplied Learning Resources across AI Engineering and Java DSA."""

import re
from typing import Any, Dict, List, Optional, Tuple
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
    # Phase 1
    {
        "phase_number": 1,
        "title": "Official Python 3 Tutorial",
        "url": "https://docs.python.org/3/tutorial/",
        "platform": "Python Docs",
        "resource_type": "Documentation",
        "notes": "Authoritative Python 3 reference covering data structures, modules, classes, and standard library.",
    },
    {
        "phase_number": 1,
        "title": "Corey Schafer — Python & OOP Tutorials",
        "url": "https://www.youtube.com/@coreyms",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Deep, clear walkthroughs on Python OOP, decorators, generators, and environments.",
    },
    {
        "phase_number": 1,
        "title": "Programming with Mosh — Python Fundamentals",
        "url": "https://www.youtube.com/@programmingwithmosh",
        "platform": "YouTube",
        "resource_type": "YouTube video",
        "notes": "Fast, structured refresh on core Python syntax and problem solving.",
    },
    {
        "phase_number": 1,
        "title": "FastAPI Official User Guide & Tutorial",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "platform": "FastAPI Docs",
        "resource_type": "Documentation",
        "notes": "Primary reference for FastAPI, Pydantic v2, dependencies, security, and SQL databases.",
    },
    {
        "phase_number": 1,
        "title": "BugBytes — Python, Django & FastAPI",
        "url": "https://www.youtube.com/@BugBytes",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Practical backend tutorials covering FastAPI, SQLAlchemy, and modern Python tooling.",
    },
    {
        "phase_number": 1,
        "title": "freeCodeCamp — Backend & Python Courses",
        "url": "https://www.youtube.com/@freecodecamp",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Long-form comprehensive courses on FastAPI, PostgreSQL, Docker, and deep learning.",
    },
    # Phase 2
    {
        "phase_number": 2,
        "title": "Complete A.I. & Machine Learning, Data Science Bootcamp",
        "url": "https://www.udemy.com/course/complete-machine-learning-and-data-science-zero-to-mastery/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Primary Udemy course for NumPy, Pandas, Scikit-learn, EDA, and ML pipelines.",
    },
    {
        "phase_number": 2,
        "title": "Krish Naik — Machine Learning & GenAI",
        "url": "https://www.youtube.com/@krishnaik06",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "End-to-end ML, stats, RAG, LangChain, and LangGraph tutorials.",
    },
    {
        "phase_number": 2,
        "title": "StatQuest with Josh Starmer",
        "url": "https://www.youtube.com/@statquest",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Crystal-clear intuition for statistics, probability, trees, ensembles, and neural nets.",
    },
    {
        "phase_number": 2,
        "title": "Codebasics — Data Science & ML",
        "url": "https://www.youtube.com/@codebasics",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Practical NumPy, Pandas, EDA, and end-to-end ML project walkthroughs.",
    },
    {
        "phase_number": 2,
        "title": "3Blue1Brown — Essence of Linear Algebra & Neural Networks",
        "url": "https://www.youtube.com/@3blue1brown",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Visual intuition for linear algebra, calculus, backpropagation, and attention.",
    },
    {
        "phase_number": 2,
        "title": "Kaggle Learn Micro-Courses",
        "url": "https://www.kaggle.com/learn",
        "platform": "Kaggle",
        "resource_type": "Practice assignment",
        "notes": "Hands-on Pandas, Data Cleaning, Intro to ML, and Intermediate ML exercises.",
    },
    # Phase 3
    {
        "phase_number": 3,
        "title": "PyTorch for Deep Learning Bootcamp",
        "url": "https://www.udemy.com/course/pytorch-for-deep-learning/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Primary Udemy course covering PyTorch tensors, autograd, CNNs, and deployment.",
    },
    {
        "phase_number": 3,
        "title": "Official PyTorch Tutorials",
        "url": "https://pytorch.org/tutorials/",
        "platform": "PyTorch",
        "resource_type": "Documentation",
        "notes": "Official guides for Datasets/DataLoaders, nn.Module, transfer learning, and TorchScript.",
    },
    {
        "phase_number": 3,
        "title": "Andrej Karpathy — Neural Networks: Zero to Hero",
        "url": "https://www.youtube.com/@AndrejKarpathy",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Essential first-principles builds of micrograd, makemore, and GPT from scratch.",
    },
    # Phase 4
    {
        "phase_number": 4,
        "title": "Full Stack Generative and Agentic AI with Python",
        "url": "https://www.udemy.com/course/full-stack-ai-with-python/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Primary Udemy resource for LLM engineering, structured outputs, RAG, and agentic systems.",
    },
    {
        "phase_number": 4,
        "title": "Hugging Face Learn Courses (NLP, LLM & Agents)",
        "url": "https://huggingface.co/learn",
        "platform": "Hugging Face",
        "resource_type": "Documentation",
        "notes": "Structured hands-on guides for transformers, tokenizers, embeddings, and evaluation.",
    },
    {
        "phase_number": 4,
        "title": "DeepLearning.AI — Generative AI & Short Courses",
        "url": "https://www.youtube.com/@DeepLearningAI",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Focused talks and tutorials on prompt engineering, function calling, RAG, and agents.",
    },
    # Phase 5
    {
        "phase_number": 5,
        "title": "LangChain Python Documentation",
        "url": "https://docs.langchain.com/",
        "platform": "LangChain",
        "resource_type": "Documentation",
        "notes": "Official docs for document loaders, text splitters, retrievers, vector stores, and LCEL.",
    },
    # Phase 6
    {
        "phase_number": 6,
        "title": "AI Agents Bootcamp: LangChain, LangGraph, RAG & MCP",
        "url": "https://www.udemy.com/course/ai-agents-bootcamp-build-with-langchain-rag-langflow-gpt/",
        "platform": "Udemy",
        "resource_type": "Udemy course",
        "notes": "Primary Udemy course on LangGraph stateful agents, tool calling, RAG, and MCP.",
    },
    {
        "phase_number": 6,
        "title": "LangGraph Official Overview & Docs",
        "url": "https://docs.langchain.com/oss/python/langgraph/overview",
        "platform": "LangGraph",
        "resource_type": "Documentation",
        "notes": "Official documentation for StateGraph, persistence, conditional edges, and HITL.",
    },
    {
        "phase_number": 6,
        "title": "Model Context Protocol (MCP) Specification & Guides",
        "url": "https://modelcontextprotocol.io/",
        "platform": "MCP",
        "resource_type": "Documentation",
        "notes": "Official MCP protocol documentation for building interoperable AI tool servers.",
    },
    {
        "phase_number": 6,
        "title": "LangChain Official YouTube Channel",
        "url": "https://www.youtube.com/@LangChain",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Deep dives on LangGraph workflows, multi-agent patterns, and LangSmith tracing.",
    },
    # DSA Resources (phase_number None -> cross-cutting DSA)
    {
        "phase_number": None,
        "title": "Striver's A2Z DSA Course Sheet",
        "url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2",
        "platform": "takeUforward",
        "resource_type": "Practice assignment",
        "notes": "Comprehensive step-by-step DSA roadmap sheet.",
    },
    {
        "phase_number": None,
        "title": "NeetCode Practice Problems (NeetCode 150)",
        "url": "https://neetcode.io/practice",
        "platform": "NeetCode",
        "resource_type": "Practice assignment",
        "notes": "Curated interview-focused problem set mapped to pattern categories.",
    },
    {
        "phase_number": None,
        "title": "NeetCode Visual DSA Roadmap",
        "url": "https://neetcode.io/roadmap",
        "platform": "NeetCode",
        "resource_type": "Documentation",
        "notes": "Dependency graph showing topic progression from Arrays to DP and Graphs.",
    },
    {
        "phase_number": None,
        "title": "LeetCode Problemset",
        "url": "https://leetcode.com/problemset/",
        "platform": "LeetCode",
        "resource_type": "LeetCode problem",
        "notes": "Canonical problem judge for Java DSA practice.",
    },
    {
        "phase_number": None,
        "title": "take U forward (Striver) YouTube",
        "url": "https://www.youtube.com/@takeUforward",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Detailed intuition, brute-to-optimal derivations, and dry runs.",
    },
    {
        "phase_number": None,
        "title": "Kunal Kushwaha — Java + DSA Bootcamp",
        "url": "https://www.youtube.com/@KunalKushwaha",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Java-first DSA explanations covering recursion, trees, and binary search.",
    },
    {
        "phase_number": None,
        "title": "NeetCode YouTube Explanations",
        "url": "https://www.youtube.com/@NeetCode",
        "platform": "YouTube",
        "resource_type": "YouTube playlist",
        "notes": "Concise visual pattern explanations and complexity analysis.",
    },
]
