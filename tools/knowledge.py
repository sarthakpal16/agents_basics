# tools/knowledge.py
#
# Tools that read and write the personal knowledge base (RAG vector store).

from rag import ingest_file, ingest_url, VectorStore

# One shared vector store instance for all knowledge-base tools.
vector_base = VectorStore()


def ingest_document(path_or_url: str) -> str:
    """
    Ingest a file or URL into the vector store.
    The agent calls this when the user wants to add a document.
    """
    # Detect whether it's a URL or a file path
    if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
        return ingest_url(path_or_url, vector_base)
    else:
        return ingest_file(path_or_url, vector_base)


def search_documents(query: str) -> str:
    """
    Search the vector store for chunks relevant to a query.
    The agent calls this when the user asks about their stored documents.
    """
    results = vector_base.search(query, n_results=4)

    if not results:
        return (
            "No relevant documents found. "
            "Try ingesting some documents first using the ingest_document tool."
        )

    # Format results so the agent can reason about them clearly
    formatted = []
    for i, result in enumerate(results):
        formatted.append(
            f"Result {i + 1}:\n"
            f"Source: {result['source']} (chunk {result['chunk']})\n"
            f"Relevance: {result['similarity']}\n"
            f"Content: {result['text']}\n"
        )

    return "\n---\n".join(formatted)


def list_documents() -> str:
    """
    List all documents currently stored in the vector store.
    The agent calls this when the user asks what has been ingested.
    """
    docs = vector_base.list_documents()

    if not docs:
        return "No documents ingested yet."

    doc_list = "\n".join(f"  - {doc}" for doc in docs)
    return f"Ingested documents:\n{doc_list}"
