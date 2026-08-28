# Feature Specification: ChromaDB Setup

**Feature Branch**: `008-chromadb-setup`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Install and configure ChromaDB as the local vector
database for the Teacher Assistant RAG pipeline. Establish the infrastructure client
and collection management layer."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Developer Creates and Retrieves a Named Collection (Priority: P1)

A developer initialises the vector store client and creates a named collection to hold
document embeddings. If a collection with that name already exists, the same collection
is returned rather than raising an error. The developer can also list all collections
and delete one by name.

**Why this priority**: Collection management is the foundational capability of the
vector store layer. Without it no documents can be stored or retrieved, making this
the prerequisite for all subsequent RAG features.

**Independent Test**: Can be fully tested offline with a temporary local directory —
create a collection, verify it appears in the list, retrieve it again and confirm it is
the same object, then delete it and confirm it no longer appears.

**Acceptance Scenarios**:

1. **Given** a configured client, **When** `get_or_create_collection("test")` is
   called twice, **Then** both calls succeed and return a collection with the same
   name.
2. **Given** a collection exists, **When** `list_collections()` is called, **Then**
   the collection name appears in the returned list.
3. **Given** a collection exists, **When** `delete_collection("test")` is called,
   **Then** the collection no longer appears in `list_collections()`.

---

### User Story 2 - Application Starts With Vector Store Errors Surfaced as Named Exceptions (Priority: P2)

A component using the vector store client receives a named, application-level error
when any ChromaDB operation fails — not a raw SDK exception. The caller can catch a
single exception type to handle all vector store failures without knowledge of the
underlying library.

**Why this priority**: Without a consistent exception boundary, any ChromaDB failure
can propagate as an unrecognised exception type, breaking callers that only expect
application-level domain errors.

**Independent Test**: Can be fully tested offline by verifying that the
`VectorStoreError` class is importable, constructable, and is a subclass of
`Exception`.

**Acceptance Scenarios**:

1. **Given** a ChromaDB operation that raises an internal SDK error, **When** the
   client method completes, **Then** the caller receives a `VectorStoreError` rather
   than a raw ChromaDB exception.
2. **Given** `VectorStoreError` is caught, **When** its message is inspected, **Then**
   it contains a description of the failure.

---

### Edge Cases

- What happens when `delete_collection()` is called for a collection that does not
  exist? → The method MUST complete without error — deleting a non-existent collection
  is a no-op.
- What happens when `get_or_create_collection()` is called with a name containing
  invalid characters? → The ChromaDB SDK raises an internal error which MUST be caught
  and re-raised as `VectorStoreError`.
- What happens when the `data/chromadb/` directory cannot be created (e.g., permission
  error)? → The ChromaDB client constructor raises an error which MUST be caught and
  re-raised as `VectorStoreError`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a client that connects to a persistent local
  ChromaDB instance using a configurable storage path.
- **FR-002**: The client MUST create a named collection if one does not exist, or
  return the existing collection if it does, in a single idempotent call.
- **FR-003**: The client MUST return the names of all existing collections as a list
  of strings.
- **FR-004**: The client MUST delete a named collection; calling delete on a
  non-existent collection MUST be a silent no-op.
- **FR-005**: All ChromaDB SDK exceptions MUST be caught at the client boundary and
  re-raised as `VectorStoreError`.
- **FR-006**: The storage path and default collection name MUST be configurable via
  the application's existing configuration system with sensible defaults.
- **FR-007**: All ChromaDB imports MUST be restricted to the vector store
  infrastructure layer.

### Key Entities

- **ChromaDBClient**: The infrastructure component that wraps the ChromaDB SDK —
  manages connection to the persistent local store and exposes collection lifecycle
  methods.
- **VectorStoreError**: A domain-level exception raised for any vector store failure,
  enabling callers to handle all storage errors with a single catch.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A collection can be created, listed, retrieved, and deleted in a single
  test run against a temporary local directory without any external services.
- **SC-002**: `VectorStoreError` is importable, catchable, and carries a descriptive
  message on construction.
- **SC-003**: Calling `delete_collection()` on a non-existent name completes in under
  100ms with no exception raised.
- **SC-004**: The storage path and default collection name are overridable via
  environment variables without code changes.

## Assumptions

- ChromaDB is added as a project dependency; its version must be compatible with the
  existing Python 3.11+ environment.
- The `data/chromadb/` storage directory is created automatically by ChromaDB on first
  use; no manual directory creation is required.
- This cluster contains no embedding or document-loading logic; those are added in a
  subsequent cluster.
- Remote ChromaDB server configuration is out of scope for Phase 2.
