# Spec: Store and Retrieve Text Embeddings

## Overview
Build the capability to store text with embeddings into
ChromaDB and retrieve similar texts by query. This is the
core read/write interface for the vector store.

## Behaviour
- ChromaDBClient extended with:
- ChromaDBClient.add_documents(collection_name: str,
  documents: list[str], embeddings: list[list[float]],
  ids: list[str], metadatas: list[dict] | None = None) -> None
  stores documents with their embeddings in the collection
- ChromaDBClient.query(collection_name: str,
  query_embedding: list[float], n_results: int = 5) ->
  list[RetrievalResult] returns top n similar documents
- RetrievalResult Pydantic model in domain/models.py:
  document_id (str), content (str), metadata (dict),
  distance (float)
- experiments/chromadb_test.py demonstrates storing 5 sample
  texts and retrieving the most similar to a query
- Output printed as rich Table with columns:
  Rank, Content Preview, Distance

## Implementation Notes
- Use collection.add() for storing
- Use collection.query() for retrieval
- query_embeddings parameter takes a list of lists
- results["documents"][0] contains the retrieved texts
- results["distances"][0] contains the similarity scores

## Constraints
- Embeddings are passed in — not generated in this class
- No embedding model calls in ChromaDBClient

## Out of Scope
- Embedding generation (covered in spec 03)
- Document chunking (covered in spec 06)