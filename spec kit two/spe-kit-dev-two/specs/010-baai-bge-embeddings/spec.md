# Feature Specification: BAAI/BGE Local Embedding Model

**Feature Branch**: `010-baai-bge-embeddings`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Install and configure the BAAI/BGE embedding model locally
as the primary embedding engine, replacing OpenAI embeddings to reduce API costs and
enable offline operation."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Developer Generates an Embedding for a Single Text (Priority: P1)

A developer passes a single text string to the embedding client and receives a
fixed-length numeric vector that captures the semantic meaning of the text. The model
runs locally without any API call, and the output can be used directly as input to the
vector store.

**Why this priority**: Single-text embedding is the atomic operation that all higher-
level embedding workflows depend on. It must work correctly before batch operations or
downstream RAG features can be built.

**Independent Test**: Can be fully tested offline by instantiating the client, calling
`embed("hello world")`, and asserting the result is a non-empty list of floats — the
model runs locally without any network call after the initial download.

**Acceptance Scenarios**:

1. **Given** an initialised embedding client, **When** `embed("hello world")` is
   called, **Then** a non-empty list of float values is returned.
2. **Given** two semantically similar texts, **When** each is embedded, **Then** the
   resulting vectors have a higher cosine similarity than two semantically dissimilar
   texts.
3. **Given** an embedding client failure, **When** `embed()` is called, **Then** a
   named embedding-specific error is raised.

---

### User Story 2 - Developer Generates Embeddings for Multiple Texts Efficiently (Priority: P2)

A developer passes a list of text strings and receives a corresponding list of
embedding vectors in a single call. Processing a batch is more efficient than calling
`embed()` in a loop because the model processes all texts together.

**Why this priority**: Batch embedding is the primary method for indexing a document
collection. Without it, loading large FAQ or document sets would be prohibitively slow.

**Independent Test**: Can be fully tested offline by calling `embed_batch(["a", "b",
"c"])` and asserting the result is a list of three vectors of equal length.

**Acceptance Scenarios**:

1. **Given** a list of three texts, **When** `embed_batch()` is called, **Then** the
   result contains exactly three vectors of equal length.
2. **Given** `embed_batch(["text"])` called with a single-element list, **When** the
   result is compared to `embed(["text"])`, **Then** the vectors are equivalent.
3. **Given** an empty list, **When** `embed_batch([])` is called, **Then** an empty
   list is returned without raising.

---

### User Story 3 - Calling Code Depends on an Interface, Not a Concrete Client (Priority: P3)

A component that needs to generate embeddings accepts an `EmbeddingClientInterface`
rather than a concrete `BGEEmbeddingClient`. This allows a different embedding model
to be substituted without changing the calling component's code.

**Why this priority**: Depending on the interface rather than the concrete client makes
the embedding layer substitutable — a prerequisite for switching between local and
cloud embedding models without rewriting callers.

**Independent Test**: Can be fully tested offline by verifying that `BGEEmbeddingClient`
is a subclass of `EmbeddingClientInterface` and that both `embed()` and `embed_batch()`
are present on the interface.

**Acceptance Scenarios**:

1. **Given** `BGEEmbeddingClient`, **When** checked against `EmbeddingClientInterface`,
   **Then** it is confirmed to be a valid implementation.
2. **Given** the interface, **When** inspected, **Then** it declares both `embed()`
   and `embed_batch()` as abstract methods.

---

### Edge Cases

- What happens when the model cannot be loaded at startup (e.g., model files
  corrupted)? → `EmbeddingError` MUST be raised at construction time so the
  application fails fast rather than at first use.
- What happens when `embed()` is called with an empty string? → The model processes
  it and returns a vector; the method MUST NOT raise.
- What happens when `embed_batch()` is called with a very large list? → The model
  processes it in one call; no artificial size limit is imposed in Phase 2.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a local embedding client that produces a
  fixed-length numeric vector for any text string without making external API calls.
- **FR-002**: The system MUST support batch embedding of a list of texts in a single
  call, returning one vector per input text in the same order.
- **FR-003**: An empty list passed to the batch method MUST return an empty list
  without raising.
- **FR-004**: The embedding model name and compute device MUST be configurable via the
  existing configuration system with sensible defaults.
- **FR-005**: All embedding library failures MUST be surfaced as `EmbeddingError`.
- **FR-006**: An abstract interface declaring `embed()` and `embed_batch()` MUST exist
  in the domain layer so that callers can depend on the interface rather than the
  concrete implementation.
- **FR-007**: All embedding library imports MUST be restricted to the embeddings
  infrastructure layer.

### Key Entities

- **EmbeddingClientInterface**: An abstract contract in the domain layer declaring
  the `embed()` and `embed_batch()` methods.
- **BGEEmbeddingClient**: A concrete implementation of `EmbeddingClientInterface` that
  uses a locally-running embedding model to produce normalised semantic vectors.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `embed("hello world")` returns a non-empty list of floats after the
  model is loaded, with no external API call.
- **SC-002**: `embed_batch(["a", "b", "c"])` returns exactly 3 vectors, each of the
  same length as a single `embed()` call.
- **SC-003**: `BGEEmbeddingClient` passes an `isinstance` check against
  `EmbeddingClientInterface`.
- **SC-004**: `embed_batch([])` returns `[]` without raising.

## Assumptions

- The model (`BAAI/bge-small-en-v1.5`) is downloaded automatically by the
  `sentence-transformers` library on first use and cached locally in `~/.cache/`.
  Subsequent runs use the cached files.
- `sentence-transformers` is added as a new project dependency.
- GPU configuration beyond CPU/CUDA selection is out of scope for Phase 2.
- Fine-tuning the embedding model is out of scope.
