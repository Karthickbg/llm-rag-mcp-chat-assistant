from services.chunks import split_into_chunks

if __name__ == "__main__":
    content = """
    Refund Policy.

    Customers can request a refund within 7 days of purchase.

    Refunds are processed within 5 business days.

    Products must be unused to qualify for a refund.
    """

    chunks = split_into_chunks(
        content,
        chunk_size=10,
        overlap=3
    )

    for index, chunk in enumerate(chunks):
        print(f"Chunk {index}: {chunk}")