import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.embeddings import generate_embedding
from services.vector_store import search_chunks


DATASET_FILE = Path(__file__).with_name("evaluation-dataset.json")
TOP_K = 3
MAX_DISTANCE = 0.40


def evaluate_question(item):
    question = item["question"]
    tenant_id = item["tenant_id"]
    expected_ids = set(item["expected_source_ids"])

    # Generate question embedding
    query_embedding = generate_embedding(question)

    # Retrieve chunks from ChromaDB
    results = search_chunks(
        tenant_id=tenant_id,
        query_embedding=query_embedding,
        limit=TOP_K,
        max_distance=MAX_DISTANCE
    )

    retrieved_ids = [
        result["id"]
        for result in results
    ]

    retrieved_set = set(retrieved_ids)

    # Find relevant retrieved chunks
    relevant_retrieved = retrieved_set.intersection(expected_ids)

    # Recall@K
    recall = (
        len(relevant_retrieved) / len(expected_ids)
        if expected_ids else 0
    )

    # Precision@K
    precision = (
        len(relevant_retrieved) / TOP_K
        if TOP_K else 0
    )

    # Reciprocal Rank
    reciprocal_rank = 0

    for rank, source_id in enumerate(retrieved_ids, start=1):
        if source_id in expected_ids:
            reciprocal_rank = 1 / rank
            break

    # Hit Rate
    hit = 1 if relevant_retrieved else 0

    return {
        "id": item["id"],
        "question": question,
        "expected": list(expected_ids),
        "retrieved": retrieved_ids,
        "recall": recall,
        "precision": precision,
        "reciprocal_rank": reciprocal_rank,
        "hit": hit
    }


def main():
    with open(DATASET_FILE, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = [
        evaluate_question(item)
        for item in dataset
    ]

    count = len(results)

    if count == 0:
        print("Evaluation dataset is empty.")
        return

    average_recall = sum(
        item["recall"] for item in results
    ) / count

    average_precision = sum(
        item["precision"] for item in results
    ) / count

    mrr = sum(
        item["reciprocal_rank"] for item in results
    ) / count

    hit_rate = sum(
        item["hit"] for item in results
    ) / count

    print("\n===== RETRIEVAL EVALUATION =====")

    for item in results:
        print(f"\nQuestion: {item['question']}")
        print(f"Expected: {item['expected']}")
        print(f"Retrieved: {item['retrieved']}")
        print(f"Recall: {item['recall']:.2f}")
        print(f"Precision: {item['precision']:.2f}")
        print(f"MRR: {item['reciprocal_rank']:.2f}")

    print("\n===== OVERALL METRICS =====")
    print(f"Questions evaluated: {count}")
    print(f"Recall@{TOP_K}: {average_recall:.2f}")
    print(f"Precision@{TOP_K}: {average_precision:.2f}")
    print(f"MRR: {mrr:.2f}")
    print(f"Hit Rate: {hit_rate:.2f}")


if __name__ == "__main__":
    main()
