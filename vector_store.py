# vector_store.py

import os
import openai
import chromadb
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPEN_AI_API_KEY")

# ─────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────

EMBEDDING_MODEL = "text-embedding-3-small"
COLLECTION_NAME = "second_brain"
CHROMA_FOLDER   = "./chroma_db"  # Where ChromaDB stores data locally


# ─────────────────────────────────────────
# VECTOR STORE CLASS
# ─────────────────────────────────────────

class VectorStore:

    def __init__(self):
        # Connect to ChromaDB — creates the folder if it doesn't exist
        self.client = chromadb.PersistentClient(path=CHROMA_FOLDER)

        # A collection is like a table in a regular database
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity for search
        )
        print(f"✅ VectorStore ready. {self.collection.count()} chunks stored.")


    def _embed(self, text: str) -> list[float]:
        """Convert a piece of text into an embedding vector."""
        response = openai.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding


    def add_chunks(self, chunks: list[str], filename: str):
        """
        Embed and store a list of text chunks from a document.
        Each chunk gets a unique ID based on filename + chunk number.
        """
        print(f"📥 Ingesting {len(chunks)} chunks from '{filename}'...")

        for i, chunk in enumerate(chunks):
            chunk_id = f"{filename}::chunk_{i}"

            # Skip if this chunk is already stored
            existing = self.collection.get(ids=[chunk_id])
            if existing["ids"]:
                print(f"   Skipping chunk {i} — already exists.")
                continue

            embedding = self._embed(chunk)

            self.collection.add(
                ids=[chunk_id],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{
                    "source": filename,
                    "chunk": i
                }]
            )

        print(f"✅ Done. Total chunks in store: {self.collection.count()}")


    def search(self, query: str, n_results: int = 4) -> list[dict]:
        """
        Search for the most semantically similar chunks to a query.
        Returns a list of results with text, source, and similarity score.
        """
        if self.collection.count() == 0:
            return []

        query_embedding = self._embed(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count())
        )

        # Format into clean list of dicts
        formatted = []
        for i in range(len(results["ids"][0])):
            formatted.append({
                "text":       results["documents"][0][i],
                "source":     results["metadatas"][0][i]["source"],
                "chunk":      results["metadatas"][0][i]["chunk"],
                "similarity": round(1 - results["distances"][0][i], 3)
                # ChromaDB returns distance, we convert to similarity
            })

        return formatted


    def list_documents(self) -> list[str]:
        """Return a list of all unique document filenames stored."""
        if self.collection.count() == 0:
            return []

        all_items = self.collection.get()
        sources = set(m["source"] for m in all_items["metadatas"])
        return sorted(list(sources))


    def delete_document(self, filename: str):
        """Remove all chunks belonging to a specific document."""
        all_items = self.collection.get()

        ids_to_delete = [
            id_ for id_, meta in zip(all_items["ids"], all_items["metadatas"])
            if meta["source"] == filename
        ]

        if not ids_to_delete:
            print(f"No document found with name '{filename}'")
            return

        self.collection.delete(ids=ids_to_delete)
        print(f"🗑️  Deleted {len(ids_to_delete)} chunks from '{filename}'")