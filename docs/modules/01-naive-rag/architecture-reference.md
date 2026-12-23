# Module 01 — Naive RAG: Architecture & Engineering Reference

**Application:** AI-Powered Blog Platform  
**Module:** 01 — Naive RAG  
**Document status:** Finalized static architecture reference  
**Scope:** Current agreed design for the first RAG architecture

> This document records the finalized architecture and technology selections for Module 01. It is a reference artifact, not a living document or implementation tracker. It is created once and is not automatically updated during subsequent phases.

## 1. Application Objective and Core Features

The AI-Powered Blog Platform is the application domain used to implement and study a baseline retrieval-augmented generation architecture. It will allow articles to be authored, published, indexed, retrieved, and queried through a grounded question-answering experience.

The objective of Module 01 is to establish a deliberately simple, explainable, and reproducible RAG baseline. The implementation should make each stage observable so that later architectures can be compared against the same article corpus, embedding model, vector store, prompt contract, and evaluation approach.

Core features:

| Feature | Responsibility |
|---|---|
| Article Manager | Create, edit, publish, unpublish, and delete articles. |
| Publication lifecycle | Treat publication as the indexing boundary for searchable content. |
| Automatic indexing | Convert published article content into chunks, embeddings, and Qdrant points. |
| Article replacement | Remove or replace the previous article vectors when published content changes. |
| Question-answering | Retrieve relevant article chunks and generate a grounded answer. |
| Retrieval Playground | Inspect the query, retrieved chunks, scores, and assembled context. |
| RAG Playground | Execute the complete question-answering pipeline. |
| Chunk Inspector | Inspect normalized text and chunk boundaries. |
| Embedding Inspector | Inspect embedding metadata and dimensions. |
| Vector Explorer | Inspect Qdrant collections, payloads, and indexed points. |
| Pipeline Visualizer | Display the sequential ingestion and QA workflows. |
| Evaluation Dashboard | Present RAGAS measurements and representative examples. |

The baseline intentionally excludes autonomous agents, reranking, hybrid retrieval, query rewriting, and conversational memory.

## 2. Complete Technology Stack

| Layer | Technology | Role |
|---|---|---|
| Operating environment | Windows, VS Code, PowerShell | Local development workflow. |
| Source control | Git | Version control and collaboration. |
| Frontend | Next.js App Router, TypeScript, npm | Engineering dashboard and application UI. |
| UI styling | Tailwind CSS, shadcn/ui | Consistent responsive interface and primitives. |
| Frontend visualization | React Flow, Recharts | Pipeline diagrams and evaluation charts. |
| Frontend state/data | React state and TanStack Query where needed | UI state and API request lifecycle. |
| Backend | Python 3.11, FastAPI, Uvicorn | HTTP API and application orchestration boundary. |
| Configuration | Pydantic Settings | Environment-based configuration and validation. |
| Relational persistence | PostgreSQL 16 | Articles, publication state, metadata, and application data. |
| ORM and migrations | SQLAlchemy 2, Alembic | Relational access and schema evolution. |
| PostgreSQL driver | Psycopg 3 | Python database connectivity. |
| RAG framework | LangChain | Text splitting, embedding interface, vector-store interface, prompt, and LLM abstractions. |
| Workflow orchestration | LangGraph | Explicit sequential ingestion and QA workflow state machines. |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | Local dense semantic embeddings. |
| Embedding runtime | Sentence Transformers on local CPU | Deterministic local embedding execution without a paid embedding API. |
| Vector database | Qdrant | Storage and similarity search for dense article chunks. |
| Vector index | Qdrant default HNSW | Approximate nearest-neighbor indexing. |
| Similarity metric | Cosine similarity | Dense vector relevance measure. |
| Generation model | Groq free tier | Answer generation from retrieved context. |
| Generation interface | LangChain Groq integration | LLM invocation through the common LangChain interface. |
| Evaluation | RAGAS | Automated RAG quality evaluation. |
| Infrastructure | Docker Compose | Local PostgreSQL and Qdrant services. |
| Testing | Pytest, HTTPX, frontend ESLint/build checks | Automated backend and frontend verification. |

The selected design has no paid infrastructure requirement for local development. Groq usage remains subject to the availability and limits of its free tier.

## 3. Global Integrations and Module-Specific Components

### Global integrations

Global integrations are shared infrastructure and adapters available to all future RAG modules:

| Integration | Shared responsibility |
|---|---|
| PostgreSQL | Durable application data, article metadata, lifecycle state, and evaluation records. |
| Qdrant integration | Collection management, point upsert, point deletion, payload filtering, and vector search. |
| Groq integration | Configured LLM client, model selection, temperature, timeout, and error handling. |
| Embeddings integration | Local Sentence Transformers model loading, embedding generation, dimension validation, and lifecycle management. |
| LangChain integration | Common document, splitter, embedding, prompt, retriever, and LLM interfaces. |
| LangGraph integration | Workflow execution, state typing, node/edge conventions, and traceable runs. |
| Evaluation integration | RAGAS dataset preparation, evaluator invocation, score persistence, and reporting. |
| Observability integration | Structured events, latency measurements, run identifiers, errors, and trace metadata. |

### Module-specific components

Module 01 owns the Naive RAG behavior and the AI-Powered Blog Platform domain:

- Article domain model, publication lifecycle, and article API.
- Article-to-document conversion and metadata contract.
- Recursive character chunking configuration.
- Naive RAG Qdrant collection and payload schema.
- Dense top-5 retrieval policy.
- Zero-shot prompt template and context assembly policy.
- Sequential LangGraph ingestion and question-answering workflows.
- Module-specific UI pages: Article Manager, Chunk Inspector, Embedding Inspector, Vector Explorer, Retrieval Playground, RAG Playground, Pipeline Visualizer, and Evaluation Dashboard.
- Module-specific evaluation questions, expected answers, and RAGAS result presentation.

The module uses global integrations through stable interfaces; it does not create separate services or duplicate infrastructure clients.

## 4. Architecture Decision Matrix

| Decision area | Available approaches | Selected strategy | Configuration | Reason for selection |
|---|---|---|---|---|
| Application shape | Microservices, modular monolith, serverless | Modular monolith | One frontend and one backend | Keeps the learning system easy to run, debug, and evolve while preserving module boundaries. |
| Article persistence | Files, PostgreSQL, document database | PostgreSQL | SQLAlchemy 2 + Psycopg 3 | Durable relational lifecycle and metadata with strong local tooling. |
| Text splitting | Fixed-width splitting, sentence splitting, recursive splitting | `RecursiveCharacterTextSplitter` | Chunk size 500 characters; overlap target 100 characters | Preserves natural separators where possible while keeping chunks predictable for a baseline. |
| Chunk overlap | No overlap, token overlap, character overlap | Character overlap | 100 characters target | Carries boundary context across adjacent chunks without making the corpus excessively redundant. |
| Embeddings | Hosted embeddings, large local model, small local model | `all-MiniLM-L6-v2` | 384 dimensions; local CPU | Fast, inexpensive, reproducible, and sufficient for a baseline on local hardware. |
| Embedding execution | Remote API, local GPU, local CPU | Local CPU | Sentence Transformers | Removes paid API dependency and supports the Windows development environment. |
| Vector storage | PostgreSQL/pgvector, Qdrant, managed vector service | Qdrant | One module collection; default HNSW | Provides a focused vector database with a clear payload/search model. |
| Vector indexing | Exact search, custom HNSW, default HNSW | Default HNSW | Qdrant defaults | Good baseline performance without prematurely tuning index parameters. |
| Distance metric | Euclidean, dot product, cosine | Cosine similarity | Collection distance = cosine | Matches normalized semantic embedding comparison and is widely understood. |
| Retrieval | Dense, sparse, hybrid, reranked | Dense similarity search | Top-K = 5 | Establishes the simplest measurable semantic baseline. |
| Retrieval depth | Top-3, top-5, top-10, dynamic | Top-5 | Return five scored chunks | Balances context coverage and prompt size for the baseline application. |
| Context assembly | Map-reduce, refine, map-rerank, stuff | Stuff | Concatenate the five retrieved chunks | Makes the prompt path transparent and provides a direct baseline for later comparisons. |
| Prompting | Zero-shot, few-shot, chain-of-thought | Zero-shot | One grounded-answer prompt; no demonstrations | Avoids adding prompt examples or hidden reasoning variables to the baseline. |
| LLM | Local LLM, paid API, Groq | Groq free tier | Temperature = 0 | Provides accessible generation with deterministic settings and no required paid service. |
| Orchestration | Direct calls, LangChain Expression Language, LangGraph | Sequential LangGraph | Typed state, explicit nodes and edges | Makes each pipeline stage inspectable and prepares a consistent workflow model for later modules. |
| Conversation memory | Persistent memory, session memory, stateless | Stateless | Each question is independent | Keeps the evaluation unit clear and avoids conversational context contamination. |
| Index trigger | Manual indexing, scheduled indexing, publication event | On article publication | Publish triggers indexing; replacement updates vectors | Aligns search visibility with the article lifecycle and prevents draft content from being searchable. |
| Query improvement | None, query rewriting, multi-query | None | Original user query | Preserves a pure dense-retrieval baseline. |
| Relevance improvement | None, reranking, cross-encoder | None | Retrieved order is Qdrant order | Avoids adding a second retrieval model before baseline behavior is measured. |
| Retrieval combination | Dense, sparse, hybrid | Dense only | No BM25 or reciprocal-rank fusion | Isolates the contribution of dense semantic retrieval. |
| Evaluation | Manual review, RAGAS, custom-only metrics | RAGAS plus manual inspection | RAGAS dataset and trace-backed examples | Provides automated baseline measurements while retaining engineering-level inspection. |
| Visualization | Logs only, static diagrams, interactive diagrams | Interactive UI | React Flow and Recharts | Makes pipeline execution, retrieval, and evaluation understandable during development. |

## 5. End-to-End Pipelines

### Article ingestion pipeline

An article becomes searchable only after publication. A publication event starts the ingestion workflow, which is idempotent for the current article version.

```mermaid
flowchart LR
    A[Author saves article] --> B[(PostgreSQL draft)]
    B --> C[Author publishes article]
    C --> D[Load published article]
    D --> E[Normalize text and metadata]
    E --> F[RecursiveCharacterTextSplitter]
    F --> G[Generate 384-dim CPU embeddings]
    G --> H[Create Qdrant points]
    H --> I[Upsert into module collection]
    I --> J[Persist indexing result]
    J --> K[Article searchable]
```

Detailed stages:

1. Validate the article title, body, identifier, publication state, and version.
2. Read the canonical published body from PostgreSQL.
3. Normalize whitespace and preserve meaningful paragraph and heading boundaries.
4. Build a LangChain `Document` with article and publication metadata.
5. Split the document recursively at preferred separators using 500-character chunks and a 100-character target overlap.
6. Generate one local CPU embedding per chunk with `all-MiniLM-L6-v2`.
7. Create a Qdrant point for each chunk, containing the 384-value vector and payload metadata.
8. Remove or supersede points belonging to the previous article version when necessary.
9. Upsert the new points into the Naive RAG collection using Qdrant’s default HNSW index and cosine distance.
10. Record indexing status, counts, duration, model, and collection metadata for observability.

### Question-answering pipeline

Each question is a stateless run. It uses only the submitted query and the currently indexed article corpus.

```mermaid
flowchart LR
    A[User question] --> B[Validate request]
    B --> C[Embed query locally]
    C --> D[Dense cosine search in Qdrant]
    D --> E[Select top 5 chunks]
    E --> F[Assemble context with Stuff]
    F --> G[Build zero-shot prompt]
    G --> H[Groq generation, temperature 0]
    H --> I[Answer and citations/metadata]
    I --> J[Record trace and evaluation fields]
```

Detailed stages:

1. Accept a question without prior conversational history.
2. Validate that the question is non-empty and within the request limits.
3. Embed the question with the same `all-MiniLM-L6-v2` model used for article chunks.
4. Search the Qdrant collection using dense cosine similarity.
5. Return the five highest-ranked chunks, including scores and article metadata.
6. Assemble the retrieved text in rank order using a Stuff context strategy.
7. Insert the context and question into the zero-shot prompt.
8. Invoke Groq at temperature 0 through the LangChain LLM adapter.
9. Return the answer, retrieved sources, scores, run identifier, and timing metadata.
10. Persist or emit the trace fields required for debugging and RAGAS evaluation.

## 6. Engineering Breakdown

### Text processing

The ingestion boundary converts an article into a canonical text representation before chunking. Processing should preserve headings, paragraphs, and meaningful punctuation while removing accidental formatting noise. Article metadata travels with every resulting chunk so retrieved context can be attributed to its source article and version.

Recommended payload fields:

| Field | Purpose |
|---|---|
| `article_id` | Stable article identity. |
| `article_version` | Published version used to produce the point. |
| `title` | Human-readable source title. |
| `slug` | Application route identifier. |
| `chunk_id` | Stable chunk identity within the article version. |
| `chunk_index` | Original order for context display. |
| `text` | Chunk text returned to the retrieval pipeline. |
| `published_at` | Publication timestamp. |
| `source_type` | Module/source discriminator, such as `blog_article`. |

### Recursive chunking

`RecursiveCharacterTextSplitter` attempts larger semantic separators before falling back to smaller separators. The selected values are:

- Chunk size: **500 characters**.
- Chunk overlap: **100 characters target**.
- Splitter: **LangChain `RecursiveCharacterTextSplitter`**.

The overlap is a target rather than a guarantee for every boundary. The implementation should preserve stable chunk ordering and record the final chunk lengths for inspection.

### Dense embeddings

Both document chunks and incoming questions use `sentence-transformers/all-MiniLM-L6-v2`. Embeddings are generated locally on CPU and have exactly 384 dimensions. The model identity and dimension must be recorded in collection/configuration metadata so that a model change cannot silently mix incompatible vectors.

### Qdrant indexing

Qdrant stores one point per chunk. The point ID must be deterministic or otherwise traceable to the article version and chunk index. The collection uses cosine similarity and Qdrant’s default HNSW configuration. Article publication performs an upsert; re-publication removes stale points or isolates versions so that deleted or superseded content cannot remain in retrieval results.

### Semantic retrieval

The query embedding is compared directly against indexed chunk vectors. The retriever performs dense similarity search and returns **top-K = 5**. No keyword search, hybrid fusion, reranking, query rewriting, or multi-query expansion is applied. Every result should include its similarity score and source payload for inspection.

### Prompt construction

Context assembly uses the **Stuff** strategy: the five retrieved chunks are formatted and inserted into one prompt. Prompting is **zero-shot** and should instruct the model to answer from supplied context, acknowledge insufficient context, and avoid presenting unsupported claims. The baseline does not add demonstrations or expose hidden chain-of-thought.

Conceptual prompt contract:

```text
System: Answer the user question using only the supplied article context.
If the context does not contain the answer, say that the answer is not available
from the provided articles. Be concise and identify the supporting sources.

Context:
{retrieved_context}

Question:
{question}
```

### Groq generation

Groq is the generation provider for the baseline. The selected model is configured through environment settings rather than hard-coded into the workflow. Temperature is **0** to reduce variation during engineering comparisons. The integration must capture request failures, latency, token metadata where available, and the model identifier in the run trace.

## 7. LangChain Components and Responsibilities

| LangChain component | Responsibility in Module 01 |
|---|---|
| `Document` | Carries chunk text and article metadata between ingestion stages. |
| `RecursiveCharacterTextSplitter` | Produces 500-character chunks with a 100-character target overlap. |
| Hugging Face/Sentence Transformers embeddings adapter | Exposes `all-MiniLM-L6-v2` through a common embedding interface. |
| Qdrant vector store integration | Creates/searches the Qdrant collection and maps points to documents. |
| Retriever interface | Encapsulates top-5 dense similarity retrieval. |
| `ChatPromptTemplate` or equivalent prompt template | Defines the zero-shot grounded-answer prompt. |
| Groq chat model integration | Invokes the configured Groq model at temperature 0. |
| Runnable composition | Connects retrieval, context formatting, prompt construction, and generation where useful inside a node. |
| Output parser | Converts the model response into the API’s answer representation. |
| Callback/tracing hooks | Captures stage timing and request metadata for observability. |

LangChain provides component interfaces and composition; LangGraph remains responsible for the explicit workflow lifecycle and state transitions.

## 8. LangGraph Workflows

### Ingestion workflow

The ingestion graph is sequential and should be safe to retry for a given article version.

```mermaid
flowchart TD
    S((START)) --> L[Load published article]
    L --> N[Normalize text and metadata]
    N --> C[Split into recursive chunks]
    C --> E[Generate local embeddings]
    E --> U[Upsert Qdrant points]
    U --> R[Record indexing result]
    R --> X((END))
```

### Question-answering workflow

```mermaid
flowchart TD
    S((START)) --> V[Validate question]
    V --> Q[Embed query]
    Q --> T[Retrieve top 5 chunks]
    T --> A[Assemble Stuff context]
    A --> P[Construct zero-shot prompt]
    P --> G[Generate with Groq]
    G --> O[Format answer and sources]
    O --> X((END))
```

### Nodes, edges, and state

| Workflow element | Design |
|---|---|
| State | Typed state containing run ID, article/question input, normalized text, chunks, embeddings metadata, retrieved documents, context, prompt metadata, answer, errors, and timings. |
| Nodes | Small single-responsibility functions: load/validate, normalize, split, embed, index/retrieve, assemble, prompt, generate, format, and record. |
| Edges | Direct sequential edges in the selected order. |
| Conditional edges | Error/termination paths may route to a structured failure result; no agent loop or autonomous branching. |
| Checkpointing | Not used for conversation memory; run metadata can be retained for observability. |
| Conversation memory | Stateless; each QA graph starts with a new state. |
| Retry policy | Safe retry for transient provider or database failures, without changing the semantic pipeline. |

The sequential graph is intentionally explicit. It allows each node to be inspected and timed while avoiding agent planning or hidden control flow.

## 9. Automatic Indexing and Article Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Draft: edit
    Draft --> Published: publish
    Published --> Published: edit and republish
    Published --> Unpublished: unpublish
    Unpublished --> Published: publish
    Published --> Deleted: delete
    Draft --> Deleted: delete
    Unpublished --> Deleted: delete
    Published --> Indexing: publication event
    Indexing --> Indexed: successful upsert
    Indexing --> IndexingFailed: error
    IndexingFailed --> Indexing: retry publication indexing
    Indexed --> Indexing: republish changed content
    Unpublished --> [*]
    Deleted --> [*]
```

Lifecycle rules:

1. Draft content remains in PostgreSQL and is not searchable.
2. Publishing emits an indexing request for the article’s current version.
3. The ingestion workflow loads the canonical published body and generates the full point set.
4. A successful indexing result marks the article version as indexed and searchable.
5. Republishing changed content replaces the prior vector set atomically from the application’s perspective, or marks the old set stale before exposing the new set.
6. Unpublishing removes the article from retrieval eligibility.
7. Deleting an article removes its relational record and associated Qdrant points.
8. Failed indexing is visible and retryable; it must not be reported as successfully searchable.

The article ID, version, and chunk identity make indexing idempotent and prevent duplicate points during retries.

## 10. Observability, Visualization, and RAGAS Evaluation

### Observability

Every ingestion and QA run should have a run identifier and structured events for:

- Workflow and node names.
- Article ID/version or question identifier.
- Input and output counts, including chunk count and retrieved result count.
- Embedding model, dimensions, vector collection, and distance metric.
- Retrieval scores and source chunk IDs.
- Prompt size and context size.
- Groq model, temperature, latency, and provider errors.
- PostgreSQL/Qdrant operation latency and failure details.
- Total workflow duration and terminal status.

Logs should avoid secrets and unnecessary full article/question payloads. The UI can expose a safe trace summary, while detailed diagnostic data remains available to developers.

### Visualization

The module dashboard should provide:

| View | Visualization responsibility |
|---|---|
| Pipeline Visualizer | React Flow diagram of ingestion and QA nodes, current stage, success, and failure. |
| Retrieval Playground | Ranked result table with scores, chunk IDs, article metadata, and context order. |
| Chunk Inspector | Chunk boundaries, lengths, overlap, and source location. |
| Embedding Inspector | Model name, dimensions, generation timing, and sample vector metadata; avoid rendering all 384 values by default. |
| Vector Explorer | Collection configuration, point counts, payload filters, and selected point details. |
| Evaluation Dashboard | Recharts-based score summaries, distributions, trend comparisons, and representative examples. |

### RAGAS evaluation

RAGAS evaluates the quality of the baseline against a curated dataset of questions, reference answers, and retrieved contexts. The evaluation run should preserve the exact configuration and corpus version used to produce each score.

The evaluation dataset should capture:

- User question.
- Expected/reference answer where available.
- Generated answer.
- Retrieved contexts and source IDs.
- Article/corpus version.
- Prompt and model configuration.
- Evaluation timestamp and run ID.

Relevant RAGAS measurements include context retrieval quality, context relevance/recall where the dataset supports it, answer faithfulness, and answer relevancy. Scores are diagnostic rather than a replacement for manual engineering review. The baseline must be compared using the same dataset and configuration before any later architecture introduces reranking, rewriting, hybrid search, or agents.

## 11. Development Roadmap

The roadmap below covers global setup followed by the eighteen implementation prompts for Module 01. The prompts are ordered so each stage has a stable foundation beneath it.

### Global setup

1. Establish the monorepo structure, environment examples, Docker Compose, PostgreSQL, FastAPI, Next.js, testing, and documentation conventions.
2. Configure shared settings, database sessions, migrations, API error handling, CORS, logging, and the global integration boundaries.
3. Add Qdrant, Groq, embeddings, LangChain, LangGraph, observability, and evaluation configuration contracts without coupling them to the UI.

### Eighteen implementation prompts

| # | Implementation prompt | Primary outcome |
|---:|---|---|
| 1 | Implement the article domain model, PostgreSQL migration, and article CRUD API. | Durable article records and API contract. |
| 2 | Build the Article Manager UI for creating, editing, listing, and deleting drafts. | Authoring workflow. |
| 3 | Implement article publication, unpublication, versioning, and lifecycle events. | Search visibility boundary. |
| 4 | Define canonical article normalization and the LangChain `Document` metadata contract. | Stable ingestion input. |
| 5 | Implement recursive chunking with 500-character chunks and a 100-character target overlap. | Deterministic chunk generation. |
| 6 | Build the Chunk Inspector with chunk ordering, lengths, overlap, and source metadata. | Text-processing visibility. |
| 7 | Integrate local `all-MiniLM-L6-v2` CPU embeddings and validate 384 dimensions. | Reproducible dense vectors. |
| 8 | Build the Embedding Inspector for model, dimension, timing, and sample metadata. | Embedding visibility. |
| 9 | Configure the Naive RAG Qdrant collection with cosine distance and default HNSW. | Vector-store foundation. |
| 10 | Implement article-version point IDs, payloads, upserts, stale-point removal, and indexing status. | Reliable automatic indexing. |
| 11 | Build the Vector Explorer for collection, payload, point, and filter inspection. | Qdrant visibility. |
| 12 | Implement dense top-5 semantic retrieval and the Retrieval Playground. | Inspectable retrieval baseline. |
| 13 | Define the zero-shot Stuff prompt and grounded-answer response contract. | Prompting baseline. |
| 14 | Integrate Groq generation at temperature 0 with structured errors and timing. | Answer generation. |
| 15 | Implement the sequential LangGraph ingestion workflow with typed state and retry-safe nodes. | Explicit indexing orchestration. |
| 16 | Implement the sequential LangGraph question-answering workflow with stateless runs. | Complete QA orchestration. |
| 17 | Build the RAG Playground, Pipeline Visualizer, structured traces, and retrieval/source display. | End-to-end engineering experience. |
| 18 | Create the RAGAS dataset/evaluation workflow and Evaluation Dashboard with repeatable reports. | Baseline quality measurement. |

The completion of these prompts produces the first Naive RAG architecture only. Subsequent architectures may extend the shared infrastructure, but they must not silently alter this reference design or its finalized baseline configuration.

