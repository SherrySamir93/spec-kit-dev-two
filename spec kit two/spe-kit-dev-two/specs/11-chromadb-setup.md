# Spec: ChromaDB Setup

## Overview
Install and configure ChromaDB as the local vector database
for the Teacher Assistant RAG pipeline. Establish the
infrastructure client and collection management layer.

## Behaviour
- ChromaDB runs as a persistent local client storing data
  in data/chromadb/ directory
- ChromaDBClient class in infrastructure/vector_store/chromadb_client.py
- ChromaDBClient receives Settings via dependency injection
- ChromaDBClient.get_or_create_collection(name: str) ->
  chromadb.Collection creates or retrieves a named collection
- ChromaDBClient.delete_collection(name: str) -> None
  deletes a named collection if it exists
- ChromaDBClient.list_collections() -> list[str] returns
  names of all existing collections
- VectorStoreError defined in domain/exceptions.py
- All chromadb exceptions caught and re-raised as VectorStoreError
- Settings extended with:
  chromadb_path: str = "data/chromadb"
  default_collection: str = "teacher-assistant"

## Implementation Notes
- Use chromadb.PersistentClient(path=settings.chromadb_path)
- data/chromadb/ directory created automatically by ChromaDB
- Collection names use snake_case

## Constraints
- No embedding logic in this spec
- No document loading in this spec
- ChromaDB imports restricted to infrastructure/vector_store/

## Out of Scope
- Remote ChromaDB server configuration
- Collection schema configuration