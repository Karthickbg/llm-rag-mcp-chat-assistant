
import chromadb

# Create a persistent ChromaDB database
client = chromadb.PersistentClient(
    path="./chroma_db"
)

# Create or reuse a collection
collection = client.get_or_create_collection(
    name="knowledge_chunks",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(
    tenant_id: str,
    external_id: str,
    chunks: list[dict]
):
    # Remove previous versions of this document's vectors
    collection.delete(
        where={
            "$and": [
                {"tenant_id": tenant_id},
                {"external_id": external_id}
            ]
        }
    )

    if not chunks:
        return

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for chunk in chunks:
        ids.append(
            f"{tenant_id}:{external_id}:{chunk['chunk_index']}"
        )

        documents.append(chunk["chunk_text"])
        embeddings.append(chunk["embedding"])

        metadatas.append({
            "tenant_id": tenant_id,
            "external_id": external_id,
            "chunk_index": chunk["chunk_index"],
            "title": chunk["title"],
            "type": chunk["type"],
            "category": chunk["category"] or "Uncategorized",
            "language": chunk["language"]
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )




def search_chunks(
    tenant_id: str,
    query_embedding: list[float],
    limit: int = 5,
    max_distance: float = 0.40
):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit,
        where={"tenant_id": tenant_id},
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    matches = []

    for index, chunk_id in enumerate(results["ids"][0]):

        distance = results["distances"][0][index]

        # Exclude chunks that are too dissimilar
        if distance > max_distance:
            continue

        matches.append({
            "id": chunk_id,
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": distance
        })

    return matches


