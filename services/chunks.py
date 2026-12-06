from services.database import get_connection
from services.vector_store import store_chunks
from services.embeddings import generate_embedding

def split_into_chunks(
    content: str,
    chunk_size: int = 100,
    overlap: int = 15
):
    words = content.split()

    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk_words = words[start:end]

        chunk = " ".join(chunk_words)

        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks



def process_knowledge_chunks(tenant_id: str):

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT *
            FROM knowledge_documents
            WHERE tenant_id = ?
        """, (tenant_id,))

        documents = cursor.fetchall()

        total_chunks = 0

        for document in documents:

            chunks = split_into_chunks(
                document["content"],
                chunk_size=100,
                overlap=15
            )

            # Remove previously generated SQLite chunks
            connection.execute("""
                DELETE FROM knowledge_chunks
                WHERE tenant_id = ?
                AND external_id = ?
            """, (
                tenant_id,
                document["external_id"]
            ))

            vector_chunks = []

            for index, chunk in enumerate(chunks):

                connection.execute("""
                    INSERT INTO knowledge_chunks (
                        tenant_id,
                        external_id,
                        chunk_index,
                        title,
                        type,
                        chunk_text,
                        category,
                        language
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    tenant_id,
                    document["external_id"],
                    index,
                    document["title"],
                    document["type"],
                    chunk,
                    document["category"],
                    document["language"]
                ))

                embedding = generate_embedding(chunk)

                vector_chunks.append({
                    "chunk_index": index,
                    "chunk_text": chunk,
                    "embedding": embedding,
                    "title": document["title"],
                    "type": document["type"],
                    "category": document["category"],
                    "language": document["language"]
                })

            # Store vectors in ChromaDB
            store_chunks(
                tenant_id=tenant_id,
                external_id=document["external_id"],
                chunks=vector_chunks
            )

            total_chunks += len(chunks)

        connection.commit()

        return {
            "message": "Knowledge processed successfully",
            "document_count": len(documents),
            "chunk_count": total_chunks
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


