# Quickstart Validation Guide: BAAI/BGE Local Embedding Model

**Feature**: 010-baai-bge-embeddings
**Date**: 2026-08-28

Steps 1–3 run **fully offline** (no API keys, no downloads). Steps 4–6 require the
model to be downloaded on first run (~130 MB); subsequent runs are offline.

---

## Prerequisites

- Project installed (`pip install -e .`) after adding `sentence-transformers`
- Working directory: repository root
- Internet connection for step 4 first run only

---

## Step 1 — Verify EmbeddingError and EmbeddingClientInterface are importable

```bash
python -c "
from teacher_assistant.domain.exceptions import EmbeddingError
from teacher_assistant.domain.interfaces import EmbeddingClientInterface
e = EmbeddingError('test'); assert str(e) == 'test'
import inspect
assert inspect.isabstract(EmbeddingClientInterface)
print('Step 1 ok: EmbeddingError and EmbeddingClientInterface importable')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify Settings has the new fields

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
s = Settings()
assert s.embedding_model == 'BAAI/bge-small-en-v1.5'
assert s.embedding_device == 'cpu'
print(f'Step 2 ok: model={s.embedding_model!r}, device={s.embedding_device!r}')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Verify BGEEmbeddingClient implements EmbeddingClientInterface

```bash
python -c "
from teacher_assistant.domain.interfaces import EmbeddingClientInterface
from teacher_assistant.infrastructure.embeddings.bge_client import BGEEmbeddingClient
assert issubclass(BGEEmbeddingClient, EmbeddingClientInterface)
print('Step 3 ok: BGEEmbeddingClient is a valid EmbeddingClientInterface implementation')
"
```

**Expected outcome**: Prints `Step 3 ok: ...`.

---

## Step 4 — Verify embed() returns a 384-dimensional vector (requires model download)

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.embeddings.bge_client import BGEEmbeddingClient
client = BGEEmbeddingClient(Settings())
vec = client.embed('hello world')
assert isinstance(vec, list) and len(vec) == 384
assert all(isinstance(x, float) for x in vec)
print(f'Step 4 ok: embed() returned {len(vec)}-dimensional vector')
"
```

**Expected outcome**: Prints `Step 4 ok: embed() returned 384-dimensional vector`.
*(First run downloads the model; subsequent runs are instant.)*

---

## Step 5 — Verify embed_batch() returns correct count and embed_batch([]) returns []

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.embeddings.bge_client import BGEEmbeddingClient
client = BGEEmbeddingClient(Settings())
vecs = client.embed_batch(['apple', 'banana', 'cherry'])
assert len(vecs) == 3 and all(len(v) == 384 for v in vecs)
empty = client.embed_batch([])
assert empty == []
print(f'Step 5 ok: embed_batch returned {len(vecs)} vectors; embed_batch([]) == []')
"
```

**Expected outcome**: Prints `Step 5 ok: ...`.

---

## Step 6 — Verify semantic similarity ordering

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.embeddings.bge_client import BGEEmbeddingClient
import math

def cosine(a, b):
    dot = sum(x*y for x,y in zip(a,b))
    return dot  # already normalised

client = BGEEmbeddingClient(Settings())
v_cat = client.embed('The cat sat on the mat.')
v_dog = client.embed('The dog lay on the rug.')
v_maths = client.embed('Solve the quadratic equation.')
sim_cat_dog = cosine(v_cat, v_dog)
sim_cat_maths = cosine(v_cat, v_maths)
assert sim_cat_dog > sim_cat_maths, f'Expected cat-dog ({sim_cat_dog:.3f}) > cat-maths ({sim_cat_maths:.3f})'
print(f'Step 6 ok: cat-dog similarity ({sim_cat_dog:.3f}) > cat-maths ({sim_cat_maths:.3f})')
"
```

**Expected outcome**: Prints `Step 6 ok: ...` with cat-dog similarity higher than
cat-maths similarity.

---

## All Steps Pass

When steps 1–3 pass offline and steps 4–6 succeed after the model download, the
BAAI/BGE embedding client is ready to be used in the RAG pipeline.
