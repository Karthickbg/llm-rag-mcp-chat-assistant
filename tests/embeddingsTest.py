from services.embeddings import generate_embedding

if __name__ == "__main__":
    text = "Refunds are processed within 5 business days."

    embedding = generate_embedding(text)

    print("Embedding dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])
