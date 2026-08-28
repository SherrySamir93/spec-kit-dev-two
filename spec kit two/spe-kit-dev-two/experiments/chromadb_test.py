"""ChromaDB store-and-retrieve experiment — run with: python experiments/chromadb_test.py

Uses placeholder unit-vector embeddings (no real embedding model required).
"""

import os
import shutil

from rich.console import Console
from rich.table import Table

from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.vector_store.chromadb_client import ChromaDBClient

# 5-dimensional unit-vector placeholder embeddings; each document has a distinct dominant axis
SAMPLE_TEXTS = [
    "Photosynthesis converts sunlight into glucose in plant cells.",
    "The Pythagorean theorem relates the sides of a right-angled triangle.",
    "The First World War began in 1914 following the assassination of Archduke Franz Ferdinand.",
    "Romeo and Juliet explores love and tragedy in Renaissance Verona.",
    "The Sahara Desert is the largest hot desert in the world, spanning northern Africa.",
]

SAMPLE_EMBEDDINGS = [
    [1.0, 0.0, 0.0, 0.0, 0.0],  # photosynthesis — axis 0
    [0.0, 1.0, 0.0, 0.0, 0.0],  # Pythagorean — axis 1
    [0.0, 0.0, 1.0, 0.0, 0.0],  # WW1 — axis 2
    [0.0, 0.0, 0.0, 1.0, 0.0],  # Romeo and Juliet — axis 3
    [0.0, 0.0, 0.0, 0.0, 1.0],  # Sahara — axis 4
]

SAMPLE_IDS = ["doc-1", "doc-2", "doc-3", "doc-4", "doc-5"]

# Query embedding closest to doc-1 (photosynthesis)
QUERY_EMBEDDING = [0.95, 0.05, 0.0, 0.0, 0.0]

COLLECTION = "chromadb-exp"
TMP_PATH = "data/_chromadb_exp"


def main() -> None:
    """Store sample texts and display the most similar results in a rich table."""
    os.makedirs(TMP_PATH, exist_ok=True)
    os.environ["CHROMADB_PATH"] = TMP_PATH

    settings = Settings()
    client = ChromaDBClient(settings)
    console = Console()

    client.add_documents(
        collection_name=COLLECTION,
        documents=SAMPLE_TEXTS,
        embeddings=SAMPLE_EMBEDDINGS,
        ids=SAMPLE_IDS,
    )

    results = client.query(COLLECTION, query_embedding=QUERY_EMBEDDING, n_results=5)

    table = Table(title="Store and Retrieve Results", show_lines=True)
    table.add_column("Rank", no_wrap=True, style="cyan")
    table.add_column("Content Preview", max_width=60, style="white")
    table.add_column("Distance", no_wrap=True, style="magenta")

    for rank, r in enumerate(results, start=1):
        table.add_row(str(rank), r.content[:60], f"{r.distance:.4f}")

    console.print(table)

    # clean up temp directory
    shutil.rmtree(TMP_PATH, ignore_errors=True)


if __name__ == "__main__":
    main()
