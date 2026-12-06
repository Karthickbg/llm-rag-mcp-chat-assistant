from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from services.embeddings import generate_embedding

if __name__ == "__main__":
    text = "Refunds are processed within 5 business days."

    embedding = generate_embedding(text)

    print("Embedding dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])
