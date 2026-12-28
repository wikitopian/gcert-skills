# Vertex AI RAG Engine Architecture & Corpus Orchestration

![Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs — Labels: Ingestion & Chunking, Hybrid Retrieval & Reranking, Grounded Generation, Enterprise Corpus + ACLs, Document AI Layout Parser, Option A: Agent Search, Option B: RAG Engine + Vector, Vertex AI Ranking API, Gemini Grounded Synthesis, Sources, Chunking, Turnkey, Custom, Reranker, Answer, ACL Sync, Parse, Embed](../../images/enterprise-rag-grounding.webp "Enterprise RAG, Vector Search & Grounding: Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs")
<!-- image-meta: {"file":"../../images/enterprise-rag-grounding.webp","skill":"gcert-agentic","section":"Enterprise RAG, Vector Search & Grounding","width":1920,"height":1120,"caption":"Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs","labels":["Ingestion & Chunking","Hybrid Retrieval & Reranking","Grounded Generation","Enterprise Corpus + ACLs","Document AI Layout Parser","Option A: Agent Search","Option B: RAG Engine + Vector","Vertex AI Ranking API","Gemini Grounded Synthesis","Sources","Chunking","Turnkey","Custom","Reranker","Answer","ACL Sync","Parse","Embed","Top-50","Grounded","Top-5"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

> [!NOTE]
> The [VPC-SC security controls](https://docs.cloud.google.com/gemini/platform/models/security-controls) and
> CMEK are supported by RAG Engine on Gemini Enterprise Agent Platform. Data residency and AXT security controls aren't
> supported.

> [!NOTE]
> If you use a RAG Engine-managed Spanner
> instance as a vector database in a location that is GA, then Google Cloud
> bills you for that Spanner instance. For more information, see
> [RAG Engine billing](https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-engine-billing).

> [!NOTE]
> You must be added to the allowlist to access
> RAG Engine in `us-central1`,
> `us-east1`, `us-east4`, and
> `europe-west1`. For users with existing projects, there is no
> impact. For users with new projects, you can try other regions.

This page describes what RAG Engine is and how it
works.

| **Description** | **Console** |
| --- | --- |
| To learn how to use the Vertex AI SDK to run RAG Engine tasks, see the [RAG quickstart for Python](https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-quickstart). | [Try RAG Engine](https://console.cloud.google.com/agent-platform/rag) |

## Overview

RAG Engine, a component of the Gemini platform,
facilitates Retrieval-Augmented Generation (RAG).
RAG Engine is also a data framework for developing
context-augmented large language model (LLM) applications. Context augmentation
occurs when you apply an LLM to your data. This implements retrieval-augmented
generation (RAG).

A common problem with LLMs is that they don't understand private knowledge, that
is, your organization's data. With RAG Engine, you can
enrich the LLM context with additional private information, so that the model
can reduce hallucinations and answer questions more accurately.

By combining additional knowledge sources with the existing knowledge that LLMs
have, a better context is provided. The improved context along with the query
enhances the quality of the LLM's response.

The following image illustrates the key concepts for understanding
RAG Engine.

*[Upstream diagram reference: The Gemini platform RAG key
concepts]*

These concepts are listed in the order of the retrieval-augmented generation
(RAG) process.

1. **Data ingestion**: Ingest data from different data sources. For example,
   local files, Cloud Storage, and Google Drive.
2. [**Data transformation**](https://docs.cloud.google.com/gemini/platform/build/rag-engine/fine-tune-rag-transformations):
   Conversion of the data in preparation for indexing. For example, data is
   split into chunks.
3. [**Embedding**](https://docs.cloud.google.com/gemini/platform/models/embeddings/get-text-embeddings):
   Numerical representations of words or pieces of text. These numbers capture
   the semantic meaning and context of the text. Similar or related words or
   text tend to have similar embeddings, which means they are closer together in
   the high-dimensional vector space.
4. **Data indexing**: RAG Engine creates an index
   called a [corpus](https://docs.cloud.google.com/gemini/platform/build/rag-engine/manage-your-rag-corpus#corpus-management). The
   index structures the knowledge base so it's optimized for searching. For
   example, the index is like a detailed table of contents for a massive
   reference book.
5. **Retrieval**: When a user asks a question or provides a prompt, the retrieval
   component in RAG Engine searches through its knowledge
   base to find information that is relevant to the query.
6. **Generation**: The retrieved information becomes the context added to the
   original user query as a guide for the generative AI model to generate
   factually
   [grounded](https://docs.cloud.google.com/gemini/platform/models/tools/grounding) and
   relevant responses.

## Supported regions

RAG Engine is supported in the following regions:

| Region | Location | Description | Launch stage |
| --- | --- | --- | --- |
| `us-central1` | Iowa | `v1` and `v1beta1` versions are supported. | Allowlist, GA |
| `us-east4` | Virginia | `v1` and `v1beta1` versions are supported. | Allowlist, GA |
| `us-east1` | Moncks Corner, SC | `v1` and `v1beta1` versions are supported. | Allowlist, Preview |
| `europe-west3` | Frankfurt, Germany | `v1` and `v1beta1` versions are supported. | GA |
| `europe-west4` | Eemshaven, Netherlands | `v1` and `v1beta1` versions are supported. | GA |
| `asia-east1` | Taiwan | `v1` and `v1beta1` versions are supported. | Preview |
| `asia-northeast1` | Tokyo | `v1` and `v1beta1` versions are supported. | Preview |
| `asia-northeast3` | Seoul | `v1` and `v1beta1` versions are supported. | Preview |
| `asia-south1` | Mumbai | `v1` and `v1beta1` versions are supported. | Preview |
| `asia-southeast1` | Singapore | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-central2` | Warsaw | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-north1` | Finland | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-southwest1` | Madrid | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-west1` | Belgium | `v1` and `v1beta1` versions are supported. | Allowlist, Preview |
| `europe-west2` | London | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-west6` | Zürich | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-west8` | Milan | `v1` and `v1beta1` versions are supported. | Preview |
| `europe-west9` | Paris | `v1` and `v1beta1` versions are supported. | Preview |
| `us-east5` | Columbus, OH | `v1` and `v1beta1` versions are supported. | Preview |
| `us-south1` | Dallas, TX | `v1` and `v1beta1` versions are supported. | Preview |
| `us-west1` | Oregon | `v1` and `v1beta1` versions are supported. | Preview |
| `us-west4` | Las Vegas, NV | `v1` and `v1beta1` versions are supported. | Preview |

- `us-central1`, `us-east1`, `us-east4`, and `europe-west1` are changed to
  `Allowlist`. If you'd like to experiment with
  RAG Engine, try other regions.

## Delete RAG Engine

For more information about deleting a RAG Engine, see
the following:

- Version 1 (v1) API
  [parameters](https://docs.cloud.google.com/gemini/platform/reference/rest/v1/projects.locations/updateRagEngineConfig)
- v1beta1 API
  [parameters](https://docs.cloud.google.com/gemini/platform/reference/rest/v1beta1/projects.locations/updateRagEngineConfig)

## What's next

- To learn how to use the Vertex AI SDK to run
  RAG Engine tasks, see [RAG quickstart for
  Python](https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-quickstart).
- To learn about grounding, see [Grounding
  overview](https://docs.cloud.google.com/gemini/platform/models/tools/grounding).
- To learn more about the responses from RAG, see
  [`GenerateContentResponse`](https://docs.cloud.google.com/gemini/platform/reference/rest/v1/GenerateContentResponse).

---

## Attribution & Provenance

- **Source**: [Vertex AI RAG Engine Architecture & Corpus Orchestration](https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-overview)
- **Copyright**: © Google LLC
- **Prose License**: [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](https://creativecommons.org/licenses/by/4.0/)
- **Code Samples License**: [Apache License, Version 2.0 (`Apache-2.0`)](https://www.apache.org/licenses/LICENSE-2.0)
- **Modifications**: Converted from Google Cloud documentation HTML to normalized GitHub-Flavored Markdown for offline Deep Skill progressive disclosure.
