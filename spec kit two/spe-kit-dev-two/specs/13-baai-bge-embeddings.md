# Spec: BAAI/BGE Local Embedding Model

## Overview
Install and configure the BAAI/BGE embedding model locally
as the primary embedding engine, replacing OpenAI embeddings
to reduce API costs and enable offline operation.

## Behaviour
- BGEEmbeddingClient class in infrastructure/embeddings/bge_client.py
- BGEEmbeddingClient.__init__ loads the model at startup:
  model name: BAAI/bge-small-en-v1.5
- BGEEmbeddingClient.embed(text: str) -> list[float]
  returns embedding vector for a single text
- BGEEmbeddingClient.embed_batch(texts: list[str]) ->
  list[list[float]] returns embeddings for a list of texts
- EmbeddingError defined in domain/exceptions.py
- All sentence-transformers exceptions caught and re-raised
  as EmbeddingError
- EmbeddingClientInterface abstract base class defined in
  domain/interfaces.py with embed() and embed_batch() methods
- BGEEmbeddingClient implements EmbeddingClientInterface
- Settings extended with:
  embedding_model: str = "BAAI/bge-small-en-v1.5"
  embedding_device: str = "cpu"

## Implementation Notes
- Use sentence_transformers.SentenceTransformer to load model
- Use model.encode() for both single and batch embedding
- normalize_embeddings=True for better cosine similarity
- Model downloads automatically on first run to ~/.cache/

## Constraints
- sentence-transformers imports restricted to
  infrastructure/embeddings/ only
- No OpenAI calls in this file

## Out of Scope
- GPU configuration beyond cpu/cuda setting
- Fine-tuning the embedding model