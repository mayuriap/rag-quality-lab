"""Retrieval evaluation: run every golden question through search and score it.

Run:  python -m app.eval_retrieval
"""

import json
from collections import defaultdict

from app import config
from app.metrics import precision_at_k, recall_at_k, reciprocal_rank
from app.search import get_vectorstore

GOLDEN_PATH = config.ROOT_DIR / "data" / "golden" / "golden_set.json"


def load_golden() -> list[dict]:
    return json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))


def evaluate(golden: list[dict], vectorstore, k: int = config.TOP_K) -> list[dict]:
    rows = []
    for entry in golden:
        relevant = entry["expected_sources"]
        if not relevant:                      # out-of-scope / ambiguous with no source
            continue
        results = vectorstore.similarity_search_with_score(entry["question"], k=k)
        retrieved = [chunk.metadata["source"] for chunk, _ in results]
        rows.append({
            "id": entry["id"],
            "category": entry["category"],
            "precision": precision_at_k(retrieved, relevant),
            "recall": recall_at_k(retrieved, relevant),
            "rr": reciprocal_rank(retrieved, relevant),
            "retrieved": retrieved,
            "relevant": relevant,
        })
    return rows


def average(rows: list[dict]) -> dict:
    n = len(rows)
    return {
        "questions": n,
        "precision": sum(r["precision"] for r in rows) / n,
        "recall": sum(r["recall"] for r in rows) / n,
        "mrr": sum(r["rr"] for r in rows) / n,
    }


def main() -> None:
    rows = evaluate(load_golden(), get_vectorstore())

    by_category = defaultdict(list)
    for r in rows:
        by_category[r["category"]].append(r)

    print(f"\n{'category':<14}{'n':>4}{'precision':>11}{'recall':>9}{'MRR':>8}")
    for category, items in by_category.items():
        a = average(items)
        print(f"{category:<14}{a['questions']:>4}{a['precision']:>11.2f}{a['recall']:>9.2f}{a['mrr']:>8.2f}")
    a = average(rows)
    print(f"{'OVERALL':<14}{a['questions']:>4}{a['precision']:>11.2f}{a['recall']:>9.2f}{a['mrr']:>8.2f}")

    print("\nQuestions where recall < 1 (something expected was not retrieved):")
    for r in rows:
        if r["recall"] < 1:
            print(f"  {r['id']}  expected={r['relevant']}  got={r['retrieved']}")


if __name__ == "__main__":
    main()