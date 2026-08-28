# Quickstart Validation Guide: ChromaDB Setup

**Feature**: 008-chromadb-setup
**Date**: 2026-08-28

All steps in this guide run **fully offline** — no OpenAI or LangSmith API keys
required.

---

## Prerequisites

- Project installed (`pip install -e .`) after adding `chromadb` to `pyproject.toml`
- Working directory: repository root

---

## Step 1 — Verify VectorStoreError is importable

```bash
python -c "
from teacher_assistant.domain.exceptions import VectorStoreError
e = VectorStoreError('test error')
assert isinstance(e, Exception)
assert str(e) == 'test error'
print('Step 1 ok: VectorStoreError importable and constructable')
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
assert s.chromadb_path == 'data/chromadb'
assert s.default_collection == 'teacher-assistant'
print(f'Step 2 ok: chromadb_path={s.chromadb_path!r}, default_collection={s.default_collection!r}')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Verify ChromaDBClient constructs and creates a collection

```bash
python -c "
import os, tempfile
os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

with tempfile.TemporaryDirectory() as tmp:
    os.environ['CHROMADB_PATH'] = tmp
    client = ChromaDBClient(Settings())
    col = client.get_or_create_collection('test-col')
    assert col.name == 'test-col'
    print('Step 3 ok: collection created')
"
```

**Expected outcome**: Prints `Step 3 ok: collection created`.

---

## Step 4 — Verify idempotent create and list_collections

```bash
python -c "
import os, tempfile
os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

with tempfile.TemporaryDirectory() as tmp:
    os.environ['CHROMADB_PATH'] = tmp
    client = ChromaDBClient(Settings())
    client.get_or_create_collection('col-a')
    client.get_or_create_collection('col-a')  # idempotent — no error
    client.get_or_create_collection('col-b')
    names = client.list_collections()
    assert 'col-a' in names and 'col-b' in names
    print(f'Step 4 ok: list_collections returns {names}')
"
```

**Expected outcome**: Prints `Step 4 ok: list_collections returns [...]`.

---

## Step 5 — Verify delete_collection removes and is a no-op when missing

```bash
python -c "
import os, tempfile
os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

with tempfile.TemporaryDirectory() as tmp:
    os.environ['CHROMADB_PATH'] = tmp
    client = ChromaDBClient(Settings())
    client.get_or_create_collection('to-delete')
    client.delete_collection('to-delete')
    assert 'to-delete' not in client.list_collections()
    client.delete_collection('to-delete')  # no-op — no error
    client.delete_collection('never-existed')  # no-op — no error
    print('Step 5 ok: delete removes collection and is silent no-op when missing')
"
```

**Expected outcome**: Prints `Step 5 ok: ...`.

---

## All Steps Pass

When all 5 offline steps succeed the ChromaDB Setup feature is complete and the project
is ready for the next RAG cluster (document embedding and FAQ indexing).
