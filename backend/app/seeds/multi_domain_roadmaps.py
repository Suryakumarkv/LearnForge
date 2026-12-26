"""Curated interview-ready roadmaps & resources across all major engineering domains."""

from typing import Any, Dict, List


def _topic(
    title: str,
    difficulty: str,
    minutes: int,
    prereqs: List[str],
    practice: List[str],
    subtopics: List[str],
) -> tuple:
    return (title, difficulty, minutes, prereqs, practice, subtopics)


DOMAIN_ROADMAPS: List[Dict[str, Any]] = [
    {
        "domain_slug": "backend-engineering",
        "title": "Backend & Distributed Systems Engineering Roadmap",
        "target_role": "Backend / SDE-2 / Microservices Engineer",
        "duration_months": 4,
        "description": "Production Java/Spring Boot & Python/FastAPI backend engineering, databases, caching, event streaming, concurrency, and backend interview mastery.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Core Language, Concurrency & API Design",
                "description": "Master Java/Python concurrency, HTTP internals, REST/gRPC contracts, and clean layered service architecture.",
                "project_assignment": "Build a thread-safe, rate-limited URL shortener & analytics API service.",
                "resources": [
                    ("Spring Boot Official Guides", "https://spring.io/guides", "Documentation", "Documentation", "Official Spring Boot REST, Security, and Data JPA guides."),
                    ("Amigoscode — Spring Boot Full Course (Video)", "https://www.youtube.com/watch?v=Cw0J6jYJtzw", "YouTube", "YouTube video", "Watch Controllers, Spring Data JPA, Postgres setup, Validation & Exception Handling (first ~2.5 hours); skip frontend client wiring."),
                    ("FastAPI Official Tutorial", "https://fastapi.tiangolo.com/tutorial/", "FastAPI Docs", "Documentation", "Modern async Python backend API design."),
                ],
                "modules": [
                    {
                        "title": "Concurrency & API Fundamentals",
                        "description": "Threads, async I/O, REST contracts, and clean architecture.",
                        "topics": [
                            _topic("HTTP, TLS & REST API Design", "Beginner", 60, [], ["Design idempotent REST endpoints with pagination and proper status codes"], ["HTTP/1.1 vs HTTP/2 vs HTTP/3", "Idempotency keys", "Pagination & versioning"]),
                            _topic("Concurrency, Threads & Locks", "Intermediate", 90, ["HTTP, TLS & REST API Design"], ["Implement producer-consumer queue and thread-safe LRU cache"], ["Thread pools & Executors", "Locks, semaphores & deadlocks", "CompletableFuture / asyncio"]),
                            _topic("Spring Boot & Dependency Injection", "Intermediate", 90, ["Concurrency, Threads & Locks"], ["Build CRUD + validation + global exception handling in Spring Boot"], ["IoC container & beans", "Validation & ControllerAdvice", "Profiles & Actuator"]),
                            _topic("gRPC & Protocol Buffers", "Intermediate", 75, ["HTTP, TLS & REST API Design"], ["Define a .proto contract and implement unary + streaming RPC"], ["Protobuf schema evolution", "HTTP/2 multiplexing", "Deadlines & retries"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Databases, Caching & Event-Driven Systems",
                "description": "SQL indexing, transactions, Redis caching patterns, Kafka messaging, and distributed consistency.",
                "project_assignment": "Build an order-processing microservice with PostgreSQL outbox, Redis cache, and Kafka events.",
                "resources": [
                    ("PostgreSQL Official Documentation", "https://www.postgresql.org/docs/", "PostgreSQL", "Documentation", "Authoritative guide to B-Tree/GIN indexes, MVCC, and query plans."),
                    ("Hussein Nasser — Backend Engineering (Beginner Playlist)", "https://www.youtube.com/playlist?list=PLQnljOFTspQUNnO4p00ua_C5mKTfldiYT", "YouTube", "YouTube playlist", "Watch core episodes on Database Indexing, ACID Transactions, HTTP/1.1 vs HTTP/2, TLS, Reverse Proxies, and WebSockets (~15 videos)."),
                ],
                "modules": [
                    {
                        "title": "Storage, Caching & Messaging",
                        "description": "Indexes, isolation levels, Redis, and Kafka.",
                        "topics": [
                            _topic("Database Indexing & Query Tuning", "Intermediate", 90, ["Spring Boot & Dependency Injection"], ["Analyze EXPLAIN ANALYZE plans and optimize slow composite queries"], ["B-Tree vs Hash vs GIN", "Covering indexes", "N+1 query elimination"]),
                            _topic("Transactions & Isolation Levels", "Intermediate", 75, ["Database Indexing & Query Tuning"], ["Prevent double-spend race conditions using optimistic/pessimistic locks"], ["ACID & MVCC", "Read Committed vs Serializable", "Optimistic vs pessimistic locking"]),
                            _topic("Redis Caching & Rate Limiting", "Intermediate", 75, ["Database Indexing & Query Tuning"], ["Implement cache-aside and token-bucket rate limiter in Redis"], ["Cache-aside vs write-through", "Cache stampede defense", "Sliding window rate limits"]),
                            _topic("Kafka & Event-Driven Architecture", "Advanced", 90, ["Transactions & Isolation Levels"], ["Implement transactional outbox pattern with idempotent consumer"], ["Partitions & consumer groups", "At-least-once vs exactly-once", "Dead-letter queues"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 3,
                "title": "Phase 3: Backend Interview Readiness & Production Patterns",
                "description": "Observability, circuit breakers, sharding, and backend SDE-1/SDE-2 interview drills.",
                "project_assignment": "Perform 3 timed backend architecture & debugging mock interviews.",
                "resources": [
                    ("ByteByteGo — System Design Interview Playlist", "https://www.youtube.com/playlist?list=PLCRMIe5FDPseVvwzRiCQBmNOVUIZSSkP8", "YouTube", "YouTube playlist", "Watch Videos 1–12 covering Rate Limiter, Consistent Hashing, Key-Value Store, URL Shortener, News Feed, and Notification System."),
                ],
                "modules": [
                    {
                        "title": "Resilience & Interview Drills",
                        "description": "Fault tolerance, distributed tracing, and interview scenarios.",
                        "topics": [
                            _topic("Resilience Patterns (Retries, Circuit Breakers)", "Intermediate", 75, ["Kafka & Event-Driven Architecture"], ["Add exponential backoff with jitter and circuit breaker to external client"], ["Exponential backoff + jitter", "Circuit breaker states", "Bulkheads & timeouts"]),
                            _topic("Backend Coding & Architecture Interviews", "Advanced", 120, ["Resilience Patterns (Retries, Circuit Breakers)"], ["Design & code an in-memory Rate Limiter + Notification Service in 45m"], ["Machine coding round prep", "API & DB trade-off walkthroughs", "Debugging production bottlenecks"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "frontend-fullstack",
        "title": "Frontend & Full-Stack Web Engineering Roadmap",
        "target_role": "Frontend / Full-Stack Engineer",
        "duration_months": 4,
        "description": "Modern TypeScript, React 19, Next.js App Router, CSS architecture, accessibility, performance, testing, and frontend system design interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Browser Internals, TypeScript & React Mastery",
                "description": "DOM, event loop, TypeScript type system, React rendering model, hooks, and accessible UI engineering.",
                "project_assignment": "Build an accessible keyboard-driven Kanban & command palette workspace.",
                "resources": [
                    ("MDN Web Docs", "https://developer.mozilla.org/en-US/", "MDN", "Documentation", "Canonical reference for HTML, CSS, DOM, Fetch, and Web APIs."),
                    ("React Official Documentation", "https://react.dev/learn", "React Docs", "Documentation", "Modern React rendering, state, effects, and server components."),
                    ("Theo (t3.gg) — Next.js App Router Deep Review", "https://www.youtube.com/watch?v=zsa9Ey9INEg", "YouTube", "YouTube video", "Watch full 30-min breakdown of App Router Server Components, Client boundaries, caching pitfalls, and production trade-offs."),
                ],
                "modules": [
                    {
                        "title": "Core Web & TypeScript",
                        "description": "Event loop, strict TypeScript, and React reconciliation.",
                        "topics": [
                            _topic("Browser Event Loop, Rendering & Web APIs", "Intermediate", 75, [], ["Trace microtasks vs macrotasks and layout/paint reflow costs"], ["Call stack & microtask queue", "Critical rendering path", "CORS, Cookies & Storage"]),
                            _topic("TypeScript Generics & Type Narrowing", "Intermediate", 75, ["Browser Event Loop, Rendering & Web APIs"], ["Write type-safe API clients with discriminated unions and Zod"], ["Generics & utility types", "Discriminated unions", "Type inference & guards"]),
                            _topic("React Rendering, Hooks & State Architecture", "Intermediate", 90, ["TypeScript Generics & Type Narrowing"], ["Optimize re-renders and build custom composable hooks"], ["Fiber reconciliation", "useMemo/useCallback trade-offs", "TanStack Query vs Zustand"]),
                            _topic("Accessibility (WCAG) & Semantic HTML", "Beginner", 60, ["Browser Event Loop, Rendering & Web APIs"], ["Audit a form and modal for full keyboard and ARIA compliance"], ["ARIA roles & focus trapping", "Keyboard navigation", "Color contrast & landmarks"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Next.js Full-Stack, Performance & Interviews",
                "description": "App Router, SSR/RSC, Core Web Vitals, web security, E2E testing, and frontend system design.",
                "project_assignment": "Build and benchmark a full-stack Next.js SaaS dashboard scoring 95+ Lighthouse.",
                "resources": [
                    ("Next.js Official Documentation", "https://nextjs.org/docs", "Next.js", "Documentation", "App Router, Server Actions, caching, and deployment."),
                    ("Web Dev Simplified — React Hooks Playlist", "https://www.youtube.com/playlist?list=PLZlA0Gpn_vH8EtggFGERCwMY5u5hOjf-h", "YouTube", "YouTube playlist", "Watch Videos 1–6 (useState, useEffect, useContext, useRef, useMemo/useCallback, custom hooks) — ~90 minutes total."),
                ],
                "modules": [
                    {
                        "title": "Next.js, Performance & System Design",
                        "description": "SSR, web vitals, security, and frontend architecture interviews.",
                        "topics": [
                            _topic("Next.js App Router, SSR & Server Actions", "Intermediate", 90, ["React Rendering, Hooks & State Architecture"], ["Implement streaming Suspense boundaries and route handlers"], ["Server vs Client Components", "Streaming SSR & caching", "Middleware & auth sessions"]),
                            _topic("Core Web Vitals & Bundle Optimization", "Intermediate", 75, ["Next.js App Router, SSR & Server Actions"], ["Eliminate CLS/LCP bottlenecks via code splitting and image sizing"], ["LCP, INP & CLS", "Code splitting & lazy loading", "Memoization & virtualization"]),
                            _topic("Frontend Security (XSS, CSRF, CSP)", "Intermediate", 60, ["Browser Event Loop, Rendering & Web APIs"], ["Configure strict Content-Security-Policy and safe token storage"], ["XSS prevention", "CSRF SameSite tokens", "HttpOnly cookies vs JWT"]),
                            _topic("Frontend System Design & UI Coding Interviews", "Advanced", 90, ["Core Web Vitals & Bundle Optimization"], ["Build Autocomplete, Infinite Scroll, and Data Grid in 45m"], ["Component API design", "State normalization", "Real-time updates (SSE/WS)"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "data-engineering",
        "title": "Data Engineering & Lakehouse Platform Roadmap",
        "target_role": "Data Engineer / Analytics Engineer",
        "duration_months": 4,
        "description": "Master advanced SQL, dimensional modeling, Python ETL, PySpark, Airflow, Kafka streaming, dbt, lakehouses, and data engineering interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Advanced SQL, Data Modeling & Python ETL",
                "description": "Window functions, query execution, Kimball dimensional modeling, and reliable Python batch ingestion.",
                "project_assignment": "Design a star-schema warehouse and Python ingestion pipeline for e-commerce events.",
                "resources": [
                    ("dbt Official Documentation", "https://docs.getdbt.com/", "dbt Docs", "Documentation", "Analytics engineering transformations, tests, and lineage."),
                    ("Zach Wilson — Free 6-Week Data Engineering Bootcamp (Playlist)", "https://www.youtube.com/playlist?list=PLwUdL9DpGWU0lhwp3WCxRsb1385KFTLYE", "YouTube", "YouTube playlist", "Watch Week 1–3 (Dimensional Modeling, Fact Data Modeling, Apache Spark fundamentals); later guest sessions are optional."),
                    ("Seattle Data Guy — Data Engineering Bootcamp Playlist", "https://www.youtube.com/playlist?list=PLXRKPZRrlvE6chKJl5jxcZHIeCOPl_bfz", "YouTube", "YouTube playlist", "Watch Videos 1–8 covering Data Engineering Roadmap, SQL modeling, ETL/ELT pipelines, and Airflow basics."),
                ],
                "modules": [
                    {
                        "title": "SQL & Dimensional Modeling",
                        "description": "Analytical SQL and Kimball warehouse design.",
                        "topics": [
                            _topic("Advanced SQL & Window Functions", "Intermediate", 90, [], ["Solve 15 analytical SQL problems using ROW_NUMBER, LAG/LEAD, and CTEs"], ["Window frames & partitions", "CTEs & recursive queries", "Skew & join optimization"]),
                            _topic("Dimensional Modeling (Star & Snowflake)", "Intermediate", 75, ["Advanced SQL & Window Functions"], ["Model SCD Type 2 customer dimensions and grain-clear fact tables"], ["Fact vs Dimension tables", "SCD Type 1/2/3", "Idempotent backfills"]),
                            _topic("Python ETL & Data Quality Checks", "Intermediate", 75, ["Advanced SQL & Window Functions"], ["Build schema-validated Parquet ETL pipeline with Great Expectations style checks"], ["Parquet & columnar storage", "Partitioning strategies", "Contract & null validation"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Distributed Processing, Orchestration & Streaming",
                "description": "Apache Spark, Airflow DAGs, Kafka streaming, lakehouse formats, and interview case studies.",
                "project_assignment": "Build an end-to-end Spark + Airflow + dbt lakehouse pipeline with data quality alerts.",
                "resources": [
                    ("Apache Spark Official Docs", "https://spark.apache.org/docs/latest/", "Spark", "Documentation", "Spark SQL, Catalyst optimizer, shuffling, and tuning."),
                    ("Apache Airflow Docs", "https://airflow.apache.org/docs/", "Airflow", "Documentation", "DAG scheduling, sensors, idempotency, and TaskFlow API."),
                ],
                "modules": [
                    {
                        "title": "Spark, Airflow, Streaming & Interviews",
                        "description": "Distributed compute, orchestration, and data architecture interviews.",
                        "topics": [
                            _topic("Apache Spark & PySpark Optimization", "Advanced", 120, ["Python ETL & Data Quality Checks"], ["Diagnose data skew, broadcast joins, and shuffle partitions in Spark UI"], ["RDD vs DataFrame", "Broadcast & sort-merge joins", "AQE & skew mitigation"]),
                            _topic("Apache Airflow & Workflow Orchestration", "Intermediate", 75, ["Python ETL & Data Quality Checks"], ["Author idempotent daily backfill DAGs with SLAs and retries"], ["TaskFlow API & XComs", "Backfill & catchup safety", "Sensors & dynamic tasks"]),
                            _topic("Kafka Streaming & Lakehouse (Iceberg/Delta)", "Advanced", 90, ["Apache Spark & PySpark Optimization"], ["Implement windowed streaming aggregation with watermarking"], ["Event time vs processing time", "Watermarks & late data", "ACID table formats"]),
                            _topic("Data Engineering System Design Interviews", "Advanced", 90, ["Kafka Streaming & Lakehouse (Iceberg/Delta)"], ["Design a real-time clickstream & billing data platform"], ["Lambda vs Kappa architecture", "Storage & compute sizing", "SQL + Python live coding"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "devops-cloud-sre",
        "title": "DevOps, Cloud Infrastructure & SRE Roadmap",
        "target_role": "DevOps / Cloud / Site Reliability Engineer",
        "duration_months": 4,
        "description": "Linux & networking internals, Docker, Kubernetes, Terraform IaC, CI/CD, AWS/GCP core services, observability, and SRE interview drills.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Linux, Networking & Containers",
                "description": "Process/memory troubleshooting, TCP/DNS/TLS, shell automation, and production Docker.",
                "project_assignment": "Containerize and harden a multi-service app with non-root images and healthchecks.",
                "resources": [
                    ("Docker Official Docs", "https://docs.docker.com/", "Docker", "Documentation", "Multi-stage builds, networking, Compose, and security."),
                    ("TechWorld with Nana — Docker Full Course (3h)", "https://www.youtube.com/watch?v=3c-iBn73dDE", "YouTube", "YouTube video", "Watch 0:00–2:15 (Images, Containers, Dockerfile, Docker Compose, Volumes, Networks); skip private registry Nexus demo."),
                ],
                "modules": [
                    {
                        "title": "OS, Networking & Docker",
                        "description": "Linux debugging, DNS/TCP/TLS, and containerization.",
                        "topics": [
                            _topic("Linux Internals & Troubleshooting", "Intermediate", 90, [], ["Debug CPU, memory, open files, and systemd logs on Linux"], ["Processes, signals & cgroups", "strace, lsof, ss, tcpdump", "File permissions & systemd"]),
                            _topic("Networking (DNS, TCP/IP, TLS, Load Balancers)", "Intermediate", 75, ["Linux Internals & Troubleshooting"], ["Trace a full HTTPS request from DNS resolution to TLS handshake"], ["DNS records & TTL", "TCP 3-way handshake", "L4 vs L7 load balancing"]),
                            _topic("Docker & Container Security", "Intermediate", 75, ["Linux Internals & Troubleshooting"], ["Shrink container image >60% with multi-stage distroless build"], ["Namespaces & overlayfs", "Multi-stage Dockerfiles", "Non-root & image scanning"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Kubernetes, Terraform, CI/CD & SRE",
                "description": "K8s orchestration, Terraform state/modules, GitHub Actions, Prometheus/Grafana, and incident response.",
                "project_assignment": "Provision a Kubernetes cluster via Terraform with automated CI/CD and Prometheus alerts.",
                "resources": [
                    ("Kubernetes Official Docs", "https://kubernetes.io/docs/home/", "Kubernetes", "Documentation", "Study Workloads (Pods/Deployments), Services, Ingress, ConfigMaps/Secrets, RBAC, and HPA."),
                    ("TechWorld with Nana — Kubernetes Full Course (4h)", "https://www.youtube.com/watch?v=X48VuDVv0do", "YouTube", "YouTube video", "Watch 0:00–2:45 (Pods, Deployments, Services, ConfigMaps, Secrets, Ingress, Minikube)."),
                    ("Terraform Docs", "https://developer.hashicorp.com/terraform/docs", "HashiCorp", "Documentation", "Providers, remote state, modules, and drift management."),
                ],
                "modules": [
                    {
                        "title": "Orchestration, IaC & Observability",
                        "description": "Kubernetes, Terraform, CI/CD, and SRE interviews.",
                        "topics": [
                            _topic("Kubernetes Architecture & Workloads", "Advanced", 120, ["Docker & Container Security"], ["Deploy Deployment + Service + Ingress + HPA with readiness probes"], ["Control plane & kubelet", "Deployments, StatefulSets", "Probes, HPA & NetworkPolicy"]),
                            _topic("Terraform Infrastructure as Code", "Intermediate", 90, ["Networking (DNS, TCP/IP, TLS, Load Balancers)"], ["Structure reusable VPC + EKS/GKE Terraform modules with remote state"], ["State locking & workspaces", "Modules & variables", "Plan/apply CI automation"]),
                            _topic("CI/CD Pipelines & GitOps", "Intermediate", 75, ["Docker & Container Security"], ["Build GitHub Actions pipeline with test, Trivy scan, and canary deploy"], ["OIDC cloud auth", "Blue/green & canary rollouts", "ArgoCD GitOps basics"]),
                            _topic("Observability, SLIs/SLOs & SRE Interviews", "Advanced", 90, ["Kubernetes Architecture & Workloads"], ["Define SLO error budgets and run a simulated outage postmortem"], ["Logs, metrics, traces", "Prometheus + Grafana", "Incident response & RCA"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "system-design",
        "title": "System Design & Architecture (HLD + LLD) Roadmap",
        "target_role": "SDE-2 / Senior / Staff Software Engineer",
        "duration_months": 3,
        "description": "High-Level Distributed System Design (HLD), databases/caching/messaging, Low-Level Object-Oriented Design (LLD), and top architecture case studies.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Core Distributed Systems Building Blocks (HLD)",
                "description": "Scalability math, load balancers, CDNs, consistent hashing, database sharding, caching, queues, and consensus.",
                "project_assignment": "Write capacity calculations and architecture diagrams for 5 distributed building blocks.",
                "resources": [
                    ("System Design Primer (GitHub)", "https://github.com/donnemartin/system-design-primer", "GitHub", "GitHub repository", "Comprehensive open-source system design reference covering scalability, caching, sharding, and Anki decks."),
                    ("ByteByteGo — System Design Interview Playlist", "https://www.youtube.com/playlist?list=PLCRMIe5FDPseVvwzRiCQBmNOVUIZSSkP8", "YouTube", "YouTube playlist", "Watch Videos 1–12 covering Rate Limiter, Consistent Hashing, Key-Value Store, URL Shortener, and Notification System."),
                    ("Gaurav Sen — System Design Playlist", "https://www.youtube.com/playlist?list=PLMCXHnjXnTnvo6alSjVkgxV-VH6EPyvoX", "YouTube", "YouTube playlist", "Watch Videos 1–18 (Load Balancing, Consistent Hashing, Sharding, CAP Theorem, and Messaging Queues)."),
                    ("Redis Architecture & Caching Patterns Docs", "https://redis.io/docs/latest/", "Redis", "Documentation", "Study cache-aside, write-through, eviction policies, and distributed locks."),
                ],
                "modules": [
                    {
                        "title": "Scalability, Storage & Messaging Foundations",
                        "description": "Latency numbers, hashing, replication, caching, and async queues.",
                        "topics": [
                            _topic("Back-of-the-Envelope Estimation & Bottlenecks", "Beginner", 60, [], ["Estimate QPS, storage, and bandwidth for 100M DAU apps"], ["QPS & peak multipliers", "Storage & memory sizing", "Latency numbers every engineer knows"]),
                            _topic("Load Balancers, API Gateways & CDNs", "Beginner", 60, ["Back-of-the-Envelope Estimation & Bottlenecks"], ["Compare L4 vs L7 load balancing, health checks, and edge caching"], ["Reverse proxies & SSL termination", "Anycast DNS & CDN cache invalidation", "API gateway auth & rate limiting"]),
                            _topic("Caching Strategies & Consistent Hashing", "Intermediate", 75, ["Back-of-the-Envelope Estimation & Bottlenecks"], ["Implement a consistent hashing ring with virtual nodes"], ["Cache-aside vs write-through", "Thundering herd & stampede protection", "Virtual nodes & rebalancing"]),
                            _topic("Database Sharding, Replication & CAP/PACELC", "Advanced", 90, ["Caching Strategies & Consistent Hashing"], ["Compare leader-follower, multi-leader, and leaderless quorum DBs"], ["Horizontal shard keys & hotspots", "Read/write quorums (W+R>N)", "Eventual vs strong consistency"]),
                            _topic("Message Queues, Pub/Sub & Backpressure", "Intermediate", 75, ["Back-of-the-Envelope Estimation & Bottlenecks"], ["Design an idempotent retry + dead-letter queue pipeline"], ["Kafka partitions & consumer groups", "At-least-once vs exactly-once", "Circuit breakers & load shedding"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Classic HLD Interview Case Studies",
                "description": "End-to-end 45-minute architecture breakdowns for real-world high-scale distributed products.",
                "project_assignment": "Author 5 structured HLD design docs covering APIs, schemas, scaling bottlenecks, and failure recovery.",
                "resources": [
                    ("Hussein Nasser — Backend & Distributed Engineering Playlist", "https://www.youtube.com/playlist?list=PLQnljOFTspQUNnO4p00ua_C5mKTfldiYT", "YouTube", "YouTube playlist", "Deep dives on database internals, WebSockets, HTTP/2, and distributed transaction pitfalls."),
                    ("Apache Kafka Architecture Documentation", "https://kafka.apache.org/documentation/", "Apache Kafka", "Documentation", "Study partitioning, replication ISR, log compaction, and stream processing."),
                    ("Martin Fowler — Software Architecture Guide", "https://martinfowler.com/architecture/", "Martin Fowler", "Documentation", "Read foundational articles on microservices trade-offs, event-driven patterns, and CQRS."),
                ],
                "modules": [
                    {
                        "title": "Production HLD Case Studies",
                        "description": "Real-time messaging, feeds, rate limiting, and search/media systems.",
                        "topics": [
                            _topic("Design a Distributed Rate Limiter & API Gateway", "Intermediate", 75, ["Caching Strategies & Consistent Hashing"], ["Compare token bucket, sliding window log, and Redis Lua scripts"], ["Token bucket vs sliding window", "Distributed Redis counters", "Fail-open vs fail-closed rules"]),
                            _topic("Design URL Shortener & Unique ID Generator (Snowflake)", "Beginner", 60, ["Database Sharding, Replication & CAP/PACELC"], ["Design collision-free base62 keys and 64-bit time-ordered IDs"], ["Base62 vs MD5 hashing", "Read-heavy caching tiers", "Clock skew handling in Snowflake"]),
                            _topic("Design Real-Time Chat (WhatsApp / Slack)", "Advanced", 90, ["Message Queues, Pub/Sub & Backpressure"], ["Architect stateful WebSocket gateways, presence, and offline push delivery"], ["Connection gateway sharding", "1:1 vs group message fan-out", "Read receipts & media uploads"]),
                            _topic("Design Social News Feed & Notification System", "Advanced", 90, ["Message Queues, Pub/Sub & Backpressure"], ["Design hybrid push/pull feed generation for celebrity hot-keys"], ["Fan-out on write vs read", "Multi-channel notification workers", "Priority queues & deduplication"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 3,
                "title": "Phase 3: Low-Level Design (LLD) & Design Patterns",
                "description": "SOLID principles, extensible OOP modeling, concurrency safety, and top LLD machine-coding interviews.",
                "project_assignment": "Implement 4 modular LLD systems with clean interfaces, unit tests, and concurrency guards.",
                "resources": [
                    ("Refactoring Guru — Design Patterns", "https://refactoring.guru/design-patterns", "Refactoring Guru", "Documentation", "Clear examples of creational, structural, and behavioral patterns."),
                    ("Concept && Coding (Shrayansh) — Low Level Design Playlist", "https://www.youtube.com/playlist?list=PL6W8uoQQ2c61X_9e6Net0WdYZidm7zooW", "YouTube", "YouTube playlist", "Watch SOLID Principles (Ep 1), Strategy/Observer/Decorator/Factory Patterns (Ep 2–5), and LLD Case Studies (Parking Lot, Elevator, Splitwise, BookMyShow)."),
                ],
                "modules": [
                    {
                        "title": "SOLID, Patterns & Machine Coding",
                        "description": "Clean OOP extensibility, UML class diagrams, and concurrency.",
                        "topics": [
                            _topic("SOLID Principles & Core Design Patterns", "Intermediate", 90, [], ["Refactor tightly coupled payment logic using Strategy + Factory"], ["Single Responsibility & DIP", "Strategy, Observer, Decorator", "Factory, Builder & Singleton safety"]),
                            _topic("LLD Case Studies: Parking Lot & Elevator System", "Intermediate", 120, ["SOLID Principles & Core Design Patterns"], ["Code clean extensible Parking Lot & multi-elevator scheduler"], ["Entity & interface modeling", "Spot allocation strategies", "Concurrent entry/exit locking"]),
                            _topic("LLD Case Studies: Splitwise, BookMyShow & Chess", "Advanced", 120, ["LLD Case Studies: Parking Lot & Elevator System"], ["Design transactional seat-locking and minimal-cash-flow debt simplification"], ["Optimistic/pessimistic seat locks", "Balance sheet simplification", "State & Undo/Redo modeling"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "mobile-engineering",
        "title": "Mobile Engineering (Android, iOS & Cross-Platform) Roadmap",
        "target_role": "Android / iOS / Mobile Engineer",
        "duration_months": 4,
        "description": "Kotlin & Jetpack Compose, SwiftUI / React Native, MVVM/MVI state architecture, offline-first persistence, performance, and mobile interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Declarative UI, Lifecycle & Architecture",
                "description": "Master Kotlin/TypeScript mobile UI, lifecycle safety, coroutines, and MVVM/MVI.",
                "project_assignment": "Build an offline-first habit & notes mobile app with local DB sync.",
                "resources": [
                    ("Android Developers Official Docs", "https://developer.android.com/courses", "Android Docs", "Documentation", "Official Jetpack Compose, Kotlin Coroutines, and architecture guides."),
                    ("Philipp Lackner — Jetpack Compose Beginner Playlist", "https://www.youtube.com/playlist?list=PLQkwcJG4YTCSpJ2NLhDTHhi6XBNfk9WiC", "YouTube", "YouTube playlist", "Complete Parts 1–12 (State, Rows/Columns, LazyColumn, Effects, Navigation Compose) before moving to Clean Architecture."),
                ],
                "modules": [
                    {
                        "title": "Mobile UI & State Architecture",
                        "description": "Compose/React Native, coroutines, and MVVM.",
                        "topics": [
                            _topic("Mobile App Lifecycle & Process Death", "Beginner", 60, [], ["Handle backgrounding, configuration changes, and saved state cleanly"], ["Activity/ViewController lifecycle", "State restoration", "Memory leak prevention"]),
                            _topic("Declarative UI (Jetpack Compose / React Native)", "Intermediate", 90, ["Mobile App Lifecycle & Process Death"], ["Build reusable list, navigation, and animation screens"], ["Unidirectional data flow", "Recomposition optimization", "Deep linking & navigation"]),
                            _topic("MVVM / MVI & Asynchronous Coroutines", "Intermediate", 90, ["Declarative UI (Jetpack Compose / React Native)"], ["Implement ViewModel + StateFlow with error/loading states"], ["Structured concurrency", "Flow / Rx streams", "Dependency injection (Hilt)"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Offline Sync, Performance & Mobile Interviews",
                "description": "Room/SQLite caching, pagination, battery/frame profiling, and mobile system design.",
                "project_assignment": "Publish a tested offline-sync feed app with pagination and CI builds.",
                "resources": [
                    ("React Native Official Docs", "https://reactnative.dev/docs/getting-started", "React Native", "Documentation", "Cross-platform native modules, navigation, and performance."),
                ],
                "modules": [
                    {
                        "title": "Offline Storage & Mobile System Design",
                        "description": "Persistence, profiling, and interview scenarios.",
                        "topics": [
                            _topic("Offline-First Persistence & Background Sync", "Intermediate", 90, ["MVVM / MVI & Asynchronous Coroutines"], ["Build single-source-of-truth Room/SQLite cache + WorkManager sync"], ["Optimistic UI updates", "Conflict resolution", "Background work scheduling"]),
                            _topic("Mobile Performance, Profiling & Interviews", "Advanced", 90, ["Offline-First Persistence & Background Sync"], ["Design an offline-capable Instagram feed & chat client"], ["60/120fps rendering", "Image caching & pagination", "Mobile system design interviews"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "cybersecurity",
        "title": "Cybersecurity & Application Security (AppSec) Roadmap",
        "target_role": "Application Security / Security Engineer",
        "duration_months": 4,
        "description": "Networking & cryptography, OWASP Top 10, OAuth2/OIDC security, threat modeling, cloud/container hardening, and AppSec interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Security Foundations, Auth & OWASP Top 10",
                "description": "Cryptography, TLS/PKI, authentication protocols, and web/API vulnerability defense.",
                "project_assignment": "Perform a full OWASP security audit and remediation PR on a web API.",
                "resources": [
                    ("OWASP Top 10 Official Project", "https://owasp.org/www-project-top-ten/", "OWASP", "Documentation", "Authoritative guide to modern web & API vulnerabilities."),
                    ("PortSwigger Web Security Academy", "https://portswigger.net/web-security", "PortSwigger", "Practice assignment", "Free interactive labs for SQLi, XSS, SSRF, CSRF, and OAuth flaws."),
                    ("LiveOverflow — Binary Exploitation & Security Course (Playlist)", "https://www.youtube.com/playlist?list=PLhixgUqwRTjxglIswKp9mpkfPNfHkzyeN", "YouTube", "YouTube playlist", "Watch bin 0x00–0x12 (Linux fundamentals, ELF binaries, Stack/Buffer Overflows, Format Strings) alongside GDB practice."),
                ],
                "modules": [
                    {
                        "title": "Crypto, Auth & Web Vulnerabilities",
                        "description": "TLS, OAuth2/JWT pitfalls, and OWASP defenses.",
                        "topics": [
                            _topic("Applied Cryptography, TLS & PKI", "Intermediate", 75, [], ["Verify symmetric vs asymmetric encryption, HMAC, and password hashing"], ["AES-GCM vs RSA/ECDSA", "TLS 1.3 handshake", "bcrypt/Argon2 & key rotation"]),
                            _topic("OWASP Top 10 (SQLi, XSS, SSRF, IDOR)", "Intermediate", 90, ["Applied Cryptography, TLS & PKI"], ["Complete PortSwigger SQLi, IDOR, and SSRF labs"], ["Parameterized queries", "Context-aware escaping", "SSRF allowlisting & BOLA"]),
                            _topic("OAuth 2.0, OIDC & JWT Security", "Intermediate", 75, ["Applied Cryptography, TLS & PKI"], ["Audit JWT alg=none, PKCE, and state CSRF defenses"], ["Authorization Code + PKCE", "Token lifetimes & revocation", "Scope & RBAC enforcement"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Threat Modeling, Cloud Security & AppSec Interviews",
                "description": "STRIDE threat modeling, SAST/DAST in CI, IAM least privilege, and security interviews.",
                "project_assignment": "Author a STRIDE threat model + automated SAST/dependency CI pipeline.",
                "resources": [
                    ("OWASP Cheat Sheet Series", "https://cheatsheetseries.owasp.org/", "OWASP", "Documentation", "Actionable secure coding checklists across stacks."),
                ],
                "modules": [
                    {
                        "title": "Threat Modeling & Security Interviews",
                        "description": "Secure SDLC, container/cloud security, and case studies.",
                        "topics": [
                            _topic("STRIDE Threat Modeling & Secure SDLC", "Intermediate", 75, ["OWASP Top 10 (SQLi, XSS, SSRF, IDOR)"], ["Write a STRIDE threat model for a multi-tenant AI RAG app"], ["Trust boundaries", "Attack trees", "SAST, DAST & SCA gates"]),
                            _topic("Cloud IAM, Secrets & AppSec Interviews", "Advanced", 90, ["STRIDE Threat Modeling & Secure SDLC"], ["Walk through 3 mock code-review and architecture vulnerability interviews"], ["Least-privilege IAM", "Supply chain (SBOM)", "Incident triage scenarios"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "dsa-interview-prep",
        "title": "DSA & Coding Interview Mastery Roadmap",
        "target_role": "SDE-1 / SDE-2 / FAANG Coding Interviews",
        "duration_months": 3,
        "description": "Structured mastery of all 26 DSA patterns combining Striver A2Z (450+ problems) and NeetCode 150 with timed mock interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Core Patterns (Arrays, Pointers, Binary Search & Linked Lists)",
                "description": "Master foundational data structures, hashing, sliding window, binary search on answers, and linked list manipulation.",
                "project_assignment": "Solve 80 foundational problems across Striver A2Z Steps 1–6 & NeetCode core.",
                "resources": [
                    ("Striver's A2Z DSA Course Sheet", "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2", "takeUforward", "Practice assignment", "Complete 450+ step-by-step DSA roadmap."),
                    ("NeetCode Roadmap", "https://neetcode.io/roadmap", "NeetCode", "Documentation", "Pattern dependency tree for coding interviews."),
                    ("Striver — Binary Search Beginner to Advanced (Playlist)", "https://www.youtube.com/playlist?list=PLgUwDviBIf0pMFMWuuvDNMAkoQFi-h0ZF", "YouTube", "YouTube playlist", "Watch BS-1 to BS-18 (BS on 1D arrays + BS on Answers like Koko/Ship/Aggressive Cows); BS on 2D arrays optional."),
                    ("Kunal Kushwaha — Java + DSA + Interview Prep Playlist", "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ", "YouTube", "YouTube playlist", "Start at Video 12 (Arrays/Binary Search/Sorting → Recursion/Backtracking → Trees); skip Videos 1–11 if you know Java basics."),
                ],
                "modules": [
                    {
                        "title": "Foundational Coding Patterns",
                        "description": "Complexity, hashing, pointers, sliding window, and BS.",
                        "topics": [
                            _topic("Complexity, Arrays, Hashing & Prefix Sum", "Easy", 90, [], ["Solve Two Sum, Subarray Sum Equals K, and Longest Consecutive Sequence"], ["Big-O time/space", "HashMap frequency patterns", "Prefix sums & Kadane"]),
                            _topic("Two Pointers & Sliding Window", "Medium", 90, ["Complexity, Arrays, Hashing & Prefix Sum"], ["Solve 3Sum, Container With Most Water, and Minimum Window Substring"], ["Fixed vs variable window", "Shrinking invariants", "In-place array partitioning"]),
                            _topic("Binary Search & Binary Search on Answer", "Medium", 90, ["Complexity, Arrays, Hashing & Prefix Sum"], ["Solve Rotated Sorted Array, Koko Eating Bananas, and Book Allocation"], ["Lower/upper bound", "Monotonic answer spaces", "2D matrix search"]),
                            _topic("Linked Lists, Stacks & Monotonic Stacks", "Medium", 90, ["Two Pointers & Sliding Window"], ["Implement LRU Cache, Reverse k-Group, and Largest Rectangle in Histogram"], ["Fast/slow pointers", "Dummy head patterns", "Next greater/smaller stack"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Trees, Graphs, Dynamic Programming & Mock Interviews",
                "description": "Master recursion/backtracking, trees/heaps/tries, graph traversals/shortest paths, DP, and timed mocks.",
                "project_assignment": "Complete 5 timed 45-minute mock coding interviews in Java/Python.",
                "resources": [
                    ("Striver — Graph Series Full Playlist (56 Videos)", "https://www.youtube.com/playlist?list=PLgUwDviBIf0oE3gA41TKO2H5bHpPd7fzn", "YouTube", "YouTube playlist", "Must watch G-1 to G-28 (BFS/DFS, Cycle Detection, Topo Sort, Shortest Path, Dijkstra) and G-45 to G-47 (MST/DSU)."),
                    ("Striver — Dynamic Programming Playlist (56 Videos)", "https://www.youtube.com/playlist?list=PLgUwDviBIf0qUlt5H_kiKYaNSqJ81PMMY", "YouTube", "YouTube playlist", "Watch DP-1 to DP-30 in sequence (1D, Grids, Subsequences, Knapsack, Strings); cover DP-35+ after first 30."),
                    ("NeetCode — Blind 75 Video Solutions Playlist", "https://www.youtube.com/playlist?list=PLot-Xpze53ldVwtstag2TL4HQhAnC8ATf", "YouTube", "YouTube playlist", "Watch only after a 20-minute solo attempt per problem; focus on the 5-minute intuition drawing first."),
                    ("LeetCode Problemset", "https://leetcode.com/problemset/", "LeetCode", "LeetCode problem", "Timed problem practice and contest drills."),
                ],
                "modules": [
                    {
                        "title": "Advanced Patterns & Interview Execution",
                        "description": "Backtracking, trees, graphs, DP, and mock rounds.",
                        "topics": [
                            _topic("Recursion, Backtracking & Tries", "Medium", 90, ["Linked Lists, Stacks & Monotonic Stacks"], ["Solve Subsets, Combination Sum, N-Queens, and Implement Trie"], ["Pick/not-pick recursion tree", "Pruning & visited sets", "Prefix tree nodes"]),
                            _topic("Binary Trees, BST & Heaps", "Medium", 120, ["Recursion, Backtracking & Tries"], ["Solve LCA, Max Path Sum, Serialize/Deserialize BT, and Median Stream"], ["DFS vs BFS level order", "BST inorder bounds", "Two-heap & top-k patterns"]),
                            _topic("Graphs, Topo Sort, Union Find & Shortest Paths", "Hard", 120, ["Binary Trees, BST & Heaps"], ["Solve Course Schedule II, Accounts Merge, Dijkstra, and Word Ladder"], ["BFS/DFS components", "Kahn's & Disjoint Set", "Dijkstra & Bellman-Ford"]),
                            _topic("Dynamic Programming & Timed Mock Interviews", "Hard", 120, ["Graphs, Topo Sort, Union Find & Shortest Paths"], ["Solve Coin Change, LIS, LCS, Edit Distance, and 3 timed 45m mocks"], ["1D/2D memo to tabulation", "Subsequence & string DP", "Explaining trade-offs aloud"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "qa-sdet",
        "title": "QA, SDET & Test Automation Engineering Roadmap",
        "target_role": "SDET / QA Automation Engineer",
        "duration_months": 3,
        "description": "Test pyramid strategy, API contract testing, Playwright/Selenium E2E automation, load testing, CI quality gates, and SDET interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Test Automation Frameworks & API Testing",
                "description": "Unit/integration testing, pytest/JUnit, REST API contract tests, and mocking.",
                "project_assignment": "Build an automated API + UI test suite integrated into GitHub Actions.",
                "resources": [
                    ("Playwright Official Docs", "https://playwright.dev/docs/intro", "Playwright", "Documentation", "Modern fast cross-browser E2E testing and trace viewer."),
                    ("Pytest Official Documentation", "https://docs.pytest.org/en/stable/", "Pytest", "Documentation", "Fixtures, parametrization, markers, and coverage."),
                    ("Automation Step by Step — Playwright Beginner Tutorials (Playlist)", "https://www.youtube.com/playlist?list=PLhW3qG5bs-L9sJKoT1LC5grGT77sfW0Z8", "YouTube", "YouTube playlist", "Complete Tutorials 1–15 (Install, First Test, Locators, Assertions, Trace Viewer, Page Object Model)."),
                ],
                "modules": [
                    {
                        "title": "Testing Strategy & API Automation",
                        "description": "Test pyramid, fixtures, and API contract suites.",
                        "topics": [
                            _topic("Test Pyramid, Fixtures & Mocking", "Beginner", 60, [], ["Write isolated unit & DB integration tests with fixtures"], ["Unit vs Integration vs E2E", "Fakes, stubs & mocks", "Deterministic test data"]),
                            _topic("REST API & Schema Contract Testing", "Intermediate", 75, ["Test Pyramid, Fixtures & Mocking"], ["Automate auth, pagination, and negative validation tests"], ["Status & schema assertions", "Auth token fixtures", "Idempotency & edge cases"]),
                            _topic("Browser E2E Automation (Playwright)", "Intermediate", 90, ["REST API & Schema Contract Testing"], ["Write flaky-free POM tests with auto-waiting and traces"], ["Page Object Model", "Network interception", "Visual & trace debugging"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: Performance Testing, CI Gates & SDET Interviews",
                "description": "Load testing (k6/Locust), CI parallelism, and SDET coding/debugging interviews.",
                "project_assignment": "Run k6/Locust load tests and enforce automated CI quality gates.",
                "resources": [
                    ("Grafana k6 Docs", "https://grafana.com/docs/k6/latest/", "k6", "Documentation", "Developer-friendly load and stress testing scripts."),
                ],
                "modules": [
                    {
                        "title": "Load Testing & SDET Interviews",
                        "description": "Performance benchmarks and SDET interview prep.",
                        "topics": [
                            _topic("Performance & Load Testing (k6 / Locust)", "Intermediate", 75, ["REST API & Schema Contract Testing"], ["Benchmark p95/p99 latency and error rates under 500 VUs"], ["Load vs stress vs soak", "p95/p99 thresholds", "Bottleneck reporting"]),
                            _topic("CI Quality Gates & SDET Interviews", "Intermediate", 90, ["Browser E2E Automation (Playwright)"], ["Design a test framework from scratch in a 45m SDET interview"], ["Sharding E2E suites", "Flake quarantine", "Test plan case studies"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "embedded-systems",
        "title": "Embedded Systems, C/C++ & Firmware Roadmap",
        "target_role": "Embedded / Firmware / Systems Engineer",
        "duration_months": 4,
        "description": "C/C++ memory & pointers, RTOS scheduling, UART/SPI/I2C protocols, interrupts/DMA, Linux kernel basics, and embedded interviews.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: Low-Level C, Memory & Peripherals",
                "description": "Pointers, volatile, bit manipulation, memory layout, UART/SPI/I2C, and interrupt handlers.",
                "project_assignment": "Write a ring-buffer UART driver and state machine in C.",
                "resources": [
                    ("cppreference.com (C & C++)", "https://en.cppreference.com/w/", "cppreference", "Documentation", "Canonical C/C++ language and standard library reference."),
                    ("Jacob Sorber — Beginner C & Pointers Playlist", "https://www.youtube.com/playlist?list=PL9IEJIKnBJjG5H0ylFAzpzs9gSmW_eICB", "YouTube", "YouTube playlist", "Focus on Pointers, Pointer Arithmetic, Arrays/Strings, Structs, and Dynamic Memory (`malloc`/`free`) lessons (first ~15 videos)."),
                ],
                "modules": [
                    {
                        "title": "C Internals & Communication Buses",
                        "description": "Memory layout, volatile, interrupts, and serial buses.",
                        "topics": [
                            _topic("C Memory Layout, Pointers & Volatile", "Intermediate", 90, [], ["Trace stack/heap/bss segments and write lock-free ring buffer"], ["Stack vs heap vs .bss/.data", "volatile & const semantics", "Bitfields & alignment"]),
                            _topic("Interrupts, DMA & Serial Protocols (UART/SPI/I2C)", "Intermediate", 90, ["C Memory Layout, Pointers & Volatile"], ["Compare SPI vs I2C vs UART timing and ISR latency rules"], ["ISR reentrancy & debouncing", "I2C pull-ups & ACK", "DMA double buffering"]),
                        ],
                    }
                ],
            },
            {
                "phase_number": 2,
                "title": "Phase 2: RTOS, Concurrency & Embedded Interviews",
                "description": "FreeRTOS tasks, mutex priority inversion, watchdog timers, and firmware interview coding.",
                "project_assignment": "Implement multi-task sensor acquisition with FreeRTOS queues and watchdog.",
                "resources": [
                    ("FreeRTOS Official Documentation", "https://www.freertos.org/Documentation/RTOS_book.html", "FreeRTOS", "Documentation", "Tasks, queues, semaphores, and real-time scheduling."),
                ],
                "modules": [
                    {
                        "title": "RTOS & Firmware Interviews",
                        "description": "Priority inheritance, deadlocks, and C bit-manipulation drills.",
                        "topics": [
                            _topic("RTOS Scheduling, Semaphores & Priority Inversion", "Advanced", 90, ["Interrupts, DMA & Serial Protocols (UART/SPI/I2C)"], ["Solve priority inversion using priority inheritance mutexes"], ["Preemptive tick scheduling", "Mutex vs binary semaphore", "Watchdog & brownout safety"]),
                            _topic("Embedded C & Systems Interview Drills", "Intermediate", 90, ["RTOS Scheduling, Semaphores & Priority Inversion"], ["Implement aligned_malloc, endianness swap, and bit-ring buffer"], ["Custom allocator design", "Endianness & bitmasks", "Hardware bring-up debugging"]),
                        ],
                    }
                ],
            },
        ],
    },
    {
        "domain_slug": "behavioral-interviews",
        "title": "Behavioral, Leadership & Engineering Interviews Roadmap",
        "target_role": "All Engineering Roles (SDE / AI / Senior)",
        "duration_months": 1,
        "description": "STAR storytelling bank, conflict & ownership scenarios, engineering trade-off communication, and salary/offer negotiation.",
        "phases": [
            {
                "phase_number": 1,
                "title": "Phase 1: STAR Story Bank & Core Engineering Signals",
                "description": "Craft 8 metrics-backed stories covering ownership, ambiguity, failure recovery, and cross-team conflict.",
                "project_assignment": "Write and rehearse 8 STAR stories tailored to your target engineering role.",
                "resources": [
                    ("Tech Interview Handbook — Behavioral", "https://www.techinterviewhandbook.org/behavioral-interview/", "Tech Interview Handbook", "Documentation", "Structured guide to STAR stories and top behavioral questions."),
                    ("Jeff Su — Common Behavioral Interview Questions (Playlist)", "https://www.youtube.com/playlist?list=PLo-kPya_Ww2wLc0USlqpuN_OAtJjc6qoP", "YouTube", "YouTube playlist", "Watch Videos 1–6 (Tell Me About Yourself, STAR/CARL behavioral structure, Strengths/Weaknesses, Conflict Resolution)."),
                ],
                "modules": [
                    {
                        "title": "Storytelling, Leadership & Offer Negotiation",
                        "description": "Structured answers, architecture storytelling, and negotiation.",
                        "topics": [
                            _topic("STAR Framework & Impact Metrics", "Beginner", 60, [], ["Draft 5 STAR stories with concrete latency, cost, or reliability metrics"], ["Situation-Task-Action-Result", "Quantifying technical impact", "I vs We clarity"]),
                            _topic("Ownership, Conflict Resolution & Failure Recovery", "Intermediate", 60, ["STAR Framework & Impact Metrics"], ["Prepare stories for missed deadline, tech disagreement, and prod incident"], ["Blameless postmortem framing", "Disagree & commit", "Mentoring & code reviews"]),
                            _topic("Project Deep-Dive Walkthroughs & Negotiation", "Intermediate", 60, ["Ownership, Conflict Resolution & Failure Recovery"], ["Deliver a crisp 5-minute architecture pitch for your flagship project"], ["Trade-off articulation", "Questions for interviewers", "Offer evaluation & negotiation"]),
                        ],
                    }
                ],
            },
        ],
    },
]
