"""ChromaDB persistent client — the only module permitted to import the chromadb SDK."""

import chromadb

from teacher_assistant.domain.exceptions import VectorStoreError
from teacher_assistant.domain.models import RetrievalResult
from teacher_assistant.infrastructure.config.settings import Settings


class ChromaDBClient:
    """Wraps chromadb.PersistentClient and exposes collection lifecycle methods."""

    def __init__(self, settings: Settings) -> None:
        """Initialise a persistent local ChromaDB client at the configured path."""
        try:
            self._client = chromadb.PersistentClient(path=settings.chromadb_path)
        except Exception as exc:
            raise VectorStoreError(str(exc)) from exc

    def get_or_create_collection(self, name: str) -> chromadb.Collection:
        """Return the named collection, creating it if it does not yet exist."""
        try:
            return self._client.get_or_create_collection(name=name)
        except Exception as exc:
            raise VectorStoreError(str(exc)) from exc

    def delete_collection(self, name: str) -> None:
        """Delete the named collection; silently no-op when the collection does not exist."""
        try:
            self._client.delete_collection(name)
        except Exception as exc:
            msg = str(exc).lower()
            if "does not exist" in msg or "not found" in msg or "no collection" in msg:
                return
            raise VectorStoreError(str(exc)) from exc

    def list_collections(self) -> list[str]:
        """Return the names of all existing collections as plain strings."""
        try:
            cols = self._client.list_collections()
            # normalise across chromadb versions that return Collection objects or strings
            return [c.name if hasattr(c, "name") else str(c) for c in cols]
        except Exception as exc:
            raise VectorStoreError(str(exc)) from exc

    def add_documents(
        self,
        collection_name: str,
        documents: list[str],
        embeddings: list[list[float]],
        ids: list[str],
        metadatas: list[dict] | None = None,
    ) -> None:
        """Store documents with their embeddings in the named collection."""
        try:
            collection = self.get_or_create_collection(collection_name)
            if metadatas is not None:
                collection.add(documents=documents, embeddings=embeddings, ids=ids, metadatas=metadatas)
            else:
                collection.add(documents=documents, embeddings=embeddings, ids=ids)
        except VectorStoreError:
            raise
        except Exception as exc:
            raise VectorStoreError(str(exc)) from exc

    def query(
        self,
        collection_name: str,
        query_embedding: list[float],
        n_results: int = 5,
    ) -> list[RetrievalResult]:
        """Return the top n_results documents most similar to query_embedding."""
        try:
            collection = self.get_or_create_collection(collection_name)
            raw = collection.query(query_embeddings=[query_embedding], n_results=n_results)
            docs = raw["documents"][0]
            if not docs:
                return []
            return [
                RetrievalResult(
                    document_id=doc_id,
                    content=content,
                    metadata=meta if meta is not None else {},
                    distance=dist,
                )
                for doc_id, content, meta, dist in zip(
                    raw["ids"][0], docs, raw["metadatas"][0], raw["distances"][0]
                )
            ]
        except VectorStoreError:
            raise
        except Exception as exc:
            raise VectorStoreError(str(exc)) from exc
