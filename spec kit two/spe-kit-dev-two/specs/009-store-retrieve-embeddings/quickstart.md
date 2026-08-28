# Quickstart Validation Guide: Store and Retrieve Text Embeddings

**Feature**: 009-store-retrieve-embeddings
**Date**: 2026-08-28

All steps run **fully offline** — no API keys required. Placeholder embeddings
(simple unit vectors) are used throughout.

---

## Prerequisites

- Project installed (`pip install -e .`)
- Working directory: repository root

---

## Step 1 — Verify RetrievalResult is importable

```bash
python -c "
from teacher_assistant.domain.models import RetrievalResult
r = RetrievalResult(document_id='d1', content='hello', metadata={'k': 'v'}, distance=0.1)
assert r.document_id == 'd1' and r.distance == 0.1 and r.metadata == {'k': 'v'}
print('Step 1 ok: RetrievalResult importable and constructable')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify add_documents stores without error

```bash
python -c "
import os
os.environ.setdefault('OPENAI_API_KEY', 'test')
os.environ['CHROMADB_PATH'] = 'data/_test_sr'
os.makedirs('data/_test_sr', exist_ok=True)
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

client = ChromaDBClient(Settings())
client.add_documents(
    collection_name='test',
    documents=['The sky is blue.', 'The grass is green.'],
    embeddings=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    ids=['d1', 'd2'],
    metadatas=[{'source': 'a'}, {'source': 'b'}],
)
print('Step 2 ok: add_documents completed without error')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Verify query returns ordered RetrievalResult list

```bash
python -c "
import os
os.environ.setdefault('OPENAI_API_KEY', 'test')
os.environ['CHROMADB_PATH'] = 'data/_test_sr'
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

client = ChromaDBClient(Settings())
# Query with embedding closest to d1
results = client.query('test', query_embedding=[1.0, 0.0, 0.0], n_results=2)
assert len(results) == 2
assert results[0].document_id == 'd1'
assert results[0].distance <= results[1].distance
assert results[0].metadata == {'source': 'a'}
print(f'Step 3 ok: top result is d1 (distance={results[0].distance:.4f})')
"
```

**Expected outcome**: Prints `Step 3 ok: top result is d1 (distance=...)`.

---

## Step 4 — Verify empty collection returns []

```bash
python -c "
import os
os.environ.setdefault('OPENAI_API_KEY', 'test')
os.environ['CHROMADB_PATH'] = 'data/_test_sr'
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

client = ChromaDBClient(Settings())
results = client.query('empty-col', query_embedding=[1.0, 0.0, 0.0], n_results=5)
assert results == []
print('Step 4 ok: empty collection returns []')
"
```

**Expected outcome**: Prints `Step 4 ok: empty collection returns []`.

---

## Step 5 — Run the experiment script

```bash
python experiments/chromadb_test.py
```

**Expected outcome**: A formatted rich table appears with columns Rank, Content
Preview, and Distance, containing one row per retrieved result. Results are ordered
by ascending distance.

---

## Cleanup

```bash
python -c "import shutil, time; time.sleep(0.3); shutil.rmtree('data/_test_sr', ignore_errors=True)"
```

---

## All Steps Pass

When steps 1–5 succeed the Store and Retrieve feature is complete and the vector store
is ready for real embeddings in the next cluster.
