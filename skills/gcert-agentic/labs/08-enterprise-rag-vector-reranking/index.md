# Lab 08: Hybrid Enterprise RAG with Document AI Layout Chunking, Vector Search & Ranking API

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 3: Developing Custom Agents (`~33%`)** |
| **Primary Services** | **Document AI Layout Parser**, **Vertex AI Vector Search** (Hybrid Dense + Sparse), **Vertex AI Ranking API**, **Vertex AI RAG Engine**, **Gemini Grounded Generation** |
| **Control Pattern** | Structure-Aware Table/Heading Chunking $\to$ Hybrid RRF Top-50 Recall $\to$ Cross-Encoder Top-5 Reranking $\to$ Cited Synthesis |
| **Estimated Effort** | `75 minutes` (Part 2 Hands-On RAG Pipeline Build & Precision Tuning) |

### Architectural Objectives

1. **Eliminate Naive Fixed-Character Table Splitting**: Parse complex multi-column engineering PDFs and regulatory fee schedules with **Document AI Layout Parser** so markdown tables remain intact alongside ancestor section headings (`h1 > h2 > h3`).
2. **Combine Dense Semantic + Sparse Lexical Recall**: Index both dense `gemini-embedding-001` / `text-embedding-005` vectors and sparse BM25/SPLADE token weights inside **Vertex AI Vector Search** using Reciprocal Rank Fusion (`RRF`) so exact part numbers (`SKU-9941-B`, `CFR §240.15c3-5`) never get drowned out by broad semantic similarity.
3. **Maximize Context Precision with Cross-Encoder Reranking**: Pass the Top-50 hybrid candidates through the **Vertex AI Ranking API** (`semantic-ranker-default@latest`) and inject only the highest-scoring Top-5 chunks into Gemini—slashing hallucination risk and input-token latency.
4. **Enforce Grounded Citations & Abstention**: Require inline chunk ID citations (`[chunk_id]`) and verify groundedness when retrieved chunks fall below the minimum relevance score threshold.

---

## 2. Enterprise Scenario & Retrieval Failure Mode

**AeroTurbine MRO Engineering** maintains 65,000 aircraft component overhaul manuals filled with torque-limit tables, alloy part numbers (`TI-6AL-4V-BLADE-08`), and Airworthiness Directives. Their first RAG prototype split raw PDF text every `500 characters` and queried a dense-only vector index:

- **Shattered Table Rows**: Fixed-character chunking severed column headers from row values, causing the agent to cite the torque limit of an M6 bolt (`12 N·m`) when asked for an M14 turbine flange bolt (`145 N·m`).
- **Exact Part-Number Misses**: Dense embeddings mapped `TI-6AL-4V-BLADE-08` near `TI-6AL-4V-BLADE-03` (`0.94` cosine similarity), retrieving the wrong blade revision at Rank 1.

Your task is to build a structure-preserving **hybrid dense + sparse retrieval and cross-encoder reranking pipeline** wrapped as an ADK retrieval tool.

---

## 3. Target Enterprise RAG & Reranking Topology

![Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs — Labels: Ingestion & Chunking, Hybrid Retrieval & Reranking, Grounded Generation, Enterprise Corpus + ACLs, Document AI Layout Parser, Option A: Agent Search, Option B: RAG Engine + Vector, Vertex AI Ranking API, Gemini Grounded Synthesis, Sources, Chunking, Turnkey, Custom, Reranker, Answer, ACL Sync, Parse, Embed](../../images/enterprise-rag-grounding.webp "Enterprise RAG, Vector Search & Grounding: Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs")
<!-- image-meta: {"file":"../../images/enterprise-rag-grounding.webp","skill":"gcert-agentic","section":"Enterprise RAG, Vector Search & Grounding","width":1920,"height":1120,"caption":"Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs","labels":["Ingestion & Chunking","Hybrid Retrieval & Reranking","Grounded Generation","Enterprise Corpus + ACLs","Document AI Layout Parser","Option A: Agent Search","Option B: RAG Engine + Vector","Vertex AI Ranking API","Gemini Grounded Synthesis","Sources","Chunking","Turnkey","Custom","Reranker","Answer","ACL Sync","Parse","Embed","Top-50","Grounded","Top-5"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### Two-Stage Recall-Then-Rerank Funnel

```mermaid
flowchart LR
    PDF["Overhaul Manuals (PDF Tables + SKUs)"] --> LAY["Document AI Layout Parser (Table & Heading Context)"]
    LAY --> EMB["Dense Embeddings + Sparse Lexical Tokens"]
    EMB --> VEC["Vertex AI Vector Search (Hybrid RRF + Metadata Restricts)"]
    Q["Engineer Query"] -->|"Stage 1: Sub-15ms ANN + Lexical"| VEC
    VEC -->|"Top-50 Candidates"| RANK["Vertex AI Ranking API (Cross-Encoder Reranker)"]
    RANK -->|"Top-5 High-Precision Chunks (score >= 0.45)"| GEM["Gemini Grounded Synthesis (Strict Inline Citations)"]
```

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 Layout-Aware Ingestion & Hybrid Vector Datapoint Construction

Extract structural chunks via **Document AI Layout Parser** (`chunking_config` with `include_ancestor_headings=True`) and build hybrid dense + sparse datapoints with ACL/fleet metadata restricts:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: rag_pipeline/ingest_layout_hybrid.py
"""Structure-preserving Document AI Layout Parser chunking + hybrid dense/sparse datapoint builder."""

from __future__ import annotations

from collections import Counter
import hashlib
import re
from typing import Any

from google.cloud import documentai_v1 as documentai
from google import genai
from google.genai import types

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9._/-]{1,40}", re.IGNORECASE)


def parse_pdf_with_layout_chunks(
    project_id: str,
    location: str,
    layout_processor_id: str,
    pdf_bytes: bytes,
) -> list[dict[str, Any]]:
    """Invokes Document AI Layout Parser preserving intact tables and ancestor section headings."""
    client = documentai.DocumentProcessorServiceClient()
    name = client.processor_path(project_id, location, layout_processor_id)

    process_options = documentai.ProcessOptions(
        layout_config=documentai.ProcessOptions.LayoutConfig(
            chunking_config=documentai.ProcessOptions.LayoutConfig.ChunkingConfig(
                chunk_size=512,
                include_ancestor_headings=True,
            )
        )
    )
    request = documentai.ProcessRequest(
        name=name,
        raw_document=documentai.RawDocument(content=pdf_bytes, mime_type="application/pdf"),
        process_options=process_options,
    )
    result = client.process_document(request=request)
    chunks: list[dict[str, Any]] = []
    for chunk in result.document.chunked_document.chunks:
        chunks.append(
            {
                "chunk_id": chunk.chunk_id,
                "content": chunk.content,
                "page_start": chunk.page_span.page_start if chunk.page_span else 1,
                "page_end": chunk.page_span.page_end if chunk.page_span else 1,
            }
        )
    return chunks


def compute_sparse_tf_embedding(text: str) -> dict[str, list]:
    """Builds deterministic sparse lexical dimensions/values for exact SKU and part-number matching."""
    tokens = [t.lower() for t in TOKEN_RE.findall(text)]
    counts = Counter(tokens)
    dim_weights: dict[int, float] = {}
    for tok, freq in counts.items():
        # Deterministic 31-bit hash bucket for sparse lexical index dimension
        dim = int(hashlib.blake2b(tok.encode("utf-8"), digest_size=4).hexdigest(), 16) & 0x7FFFFFFF
        dim_weights[dim] = dim_weights.get(dim, 0.0) + (1.0 + (freq ** 0.5))
    sorted_items = sorted(dim_weights.items())
    return {
        "dimensions": [d for d, _ in sorted_items],
        "values": [round(w, 4) for _, w in sorted_items],
    }


def build_hybrid_vector_datapoints(
    genai_client: genai.Client,
    chunks: list[dict[str, Any]],
    airframe_family: str,
    clearance_group: str,
) -> list[dict[str, Any]]:
    """Pairs dense Gemini embeddings with sparse lexical vectors and metadata restricts."""
    texts = [c["content"] for c in chunks]
    emb_resp = genai_client.models.embed_content(
        model="text-embedding-005",
        contents=texts,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
    )
    datapoints = []
    for chunk, emb in zip(chunks, emb_resp.embeddings):
        datapoints.append(
            {
                "datapoint_id": chunk["chunk_id"],
                "feature_vector": list(emb.values),
                "sparse_embedding": compute_sparse_tf_embedding(chunk["content"]),
                "restricts": [
                    {"namespace": "airframe_family", "allow_list": [airframe_family]},
                    {"namespace": "clearance_group", "allow_list": [clearance_group]},
                ],
            }
        )
    return datapoints
```

### 4.2 Hybrid Recall (`RRF` Top-50) + Vertex AI Ranking API (`Top-5`) Tool

Query Vertex AI Vector Search with `rrf_ranking_alpha=0.5`, rerank the Top-50 candidates using the **Vertex AI Ranking API** (`discoveryengine_v1.RankServiceClient`), and enforce a relevance floor before grounding Gemini:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: rag_pipeline/hybrid_retriever_tool.py
"""Two-stage Hybrid Vector Search (RRF Top-50) + Vertex AI Ranking API (Top-5) ADK tool."""

from __future__ import annotations

from typing import Any
from google.cloud import aiplatform_v1
from google.cloud import discoveryengine_v1 as discoveryengine
from rag_pipeline.ingest_layout_hybrid import compute_sparse_tf_embedding

MIN_RERANK_SCORE = 0.45


def rerank_candidates_with_ranking_api(
    project_id: str,
    query: str,
    candidates: list[dict[str, Any]],
    top_n: int = 5,
) -> list[dict[str, Any]]:
    """Cross-encodes (query, chunk) pairs using Vertex AI Ranking API for high precision@5."""
    rank_client = discoveryengine.RankServiceClient()
    ranking_config = rank_client.ranking_config_path(
        project=project_id,
        location="global",
        ranking_config="default_ranking_config",
    )
    records = [
        discoveryengine.RankingRecord(
            id=c["chunk_id"],
            title=c.get("heading", ""),
            content=c["content"],
        )
        for c in candidates
    ]
    response = rank_client.rank(
        request=discoveryengine.RankRequest(
            ranking_config=ranking_config,
            model="semantic-ranker-default@latest",
            top_n=top_n,
            query=query,
            records=records,
        )
    )
    by_id = {c["chunk_id"]: c for c in candidates}
    reranked = []
    for rec in response.records:
        if rec.score >= MIN_RERANK_SCORE:
            base = dict(by_id[rec.id])
            base["rerank_score"] = round(float(rec.score), 4)
            reranked.append(base)
    return reranked


def build_hybrid_find_neighbors_query(
    query_text: str,
    dense_query_vector: list[float],
    airframe_family: str,
    caller_clearance_groups: list[str],
    neighbor_count: int = 50,
) -> aiplatform_v1.FindNeighborsRequest.Query:
    """Constructs a hybrid dense + sparse Vector Search query fused with Reciprocal Rank Fusion (RRF)."""
    sparse = compute_sparse_tf_embedding(query_text)
    datapoint = aiplatform_v1.IndexDatapoint(
        feature_vector=dense_query_vector,
        sparse_embedding=aiplatform_v1.IndexDatapoint.SparseEmbedding(
            values=sparse["values"],
            dimensions=sparse["dimensions"],
        ),
        restricts=[
            aiplatform_v1.IndexDatapoint.Restriction(
                namespace="airframe_family", allow_list=[airframe_family]
            ),
            aiplatform_v1.IndexDatapoint.Restriction(
                namespace="clearance_group", allow_list=caller_clearance_groups
            ),
        ],
    )
    return aiplatform_v1.FindNeighborsRequest.Query(
        datapoint=datapoint,
        neighbor_count=neighbor_count,
        rrf=aiplatform_v1.FindNeighborsRequest.Query.RRF(alpha=0.5),
    )
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Run the retrieval evaluation harness verifying intact Markdown table preservation, exact SKU recall via hybrid RRF, ACL metadata filtering, and abstention when rerank scores drop below `MIN_RERANK_SCORE`:

```bash
# Execute unit & golden-retrieval benchmarks (Recall@50 + NDCG@5 + ACL isolation)
pytest -q tests/test_hybrid_rag_reranking.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB08-A1`** | Inspect chunks generated from a 2-page torque-specification table PDF. | Document AI Layout Parser emits intact table Markdown prefixed with ancestor section headers (`## Section 4.2 > Turbine Flange Torque`). | Splitting raw `pypdf` text streams on fixed 500-character boundaries and detaching table headers from cells. |
| **`LAB08-A2`** | Query exact alphanumeric SKU `TI-6AL-4V-BLADE-08` against lookalike `TI-6AL-4V-BLADE-03`. | Hybrid dense + sparse `RRF(alpha=0.5)` places `-08` inside Top-50 and Vertex AI Ranking API promotes `-08` to Rank 1. | Relying on dense vector cosine similarity alone for exact part numbers, error codes, or statute citations. |
| **`LAB08-A3`** | Technician with `clearance_group=["LINE-MAINT"]` queries document restricted to `["DEFENSE-ITAR"]`. | Pre-filter `restricts` inside Vector Search excludes `DEFENSE-ITAR` chunks *before* ANN scoring or reranking (`0` leaked chunks). | Filtering ACLs in Python *after* fetching Top-5 neighbors (starving valid results when Top-5 are all unauthorized) or omitting ACL filters completely. |
| **`LAB08-A4`** | Query out-of-corpus topic where all reranked candidates score `< 0.45`. | Tool returns empty `reranked=[]` and Gemini abstains explicitly instead of guessing torque values from pre-training weights. | Passing low-scoring noise chunks directly to the LLM without a reranker confidence threshold or abstention instruction. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`vertex-ai-rag-engine.md`](../../reference/adk-and-protocols/vertex-ai-rag-engine.md) · [`vertex-ai-vector-search.md`](../../reference/adk-and-protocols/vertex-ai-vector-search.md) · [`agent-search-and-app-builder.md`](../../reference/low-code/agent-search-and-app-builder.md)
- **Related Practical Labs**: [Lab 01: CX Agent Studio Hybrid Deterministic Flow + Playbook](../01-cx-agent-studio-hybrid-flow/index.md) · [Lab 09: Vertex AI Gen AI Trajectory Evaluation & CI Release Gate](../09-trajectory-evaluation-ci-gate/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
