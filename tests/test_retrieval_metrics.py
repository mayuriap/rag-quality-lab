import pytest

from app.metrics import precision_at_k, recall_at_k, reciprocal_rank

RELEVANT = ["products/CA-EVERYDAY", "products/CA-PLUS"]
RETRIEVED = ["products/CA-EVERYDAY", "overdraft_guide.md", "products/CA-PLUS", "saving_policy.md"]


def test_worked_example_g010():
    assert precision_at_k(RETRIEVED, RELEVANT) == 0.5
    assert recall_at_k(RETRIEVED, RELEVANT) == 1.0
    assert reciprocal_rank(RETRIEVED, RELEVANT) == 1.0


def test_first_hit_at_rank_two_scores_half():
    assert reciprocal_rank(["overdraft_guide.md", "products/CA-PLUS"], RELEVANT) == 0.5


def test_nothing_relevant_returned_scores_zero():
    miss = ["overdraft_guide.md", "saving_policy.md"]
    assert precision_at_k(miss, RELEVANT) == 0.0
    assert recall_at_k(miss, RELEVANT) == 0.0
    assert reciprocal_rank(miss, RELEVANT) == 0.0


def test_duplicate_chunks_from_one_source_count_once():
    dupes = ["overdraft_guide.md", "overdraft_guide.md", "products/CA-PLUS"]
    assert recall_at_k(dupes, RELEVANT) == 0.5
    assert reciprocal_rank(dupes, RELEVANT) == 0.5


def test_partial_recall():
    assert recall_at_k(["products/CA-PLUS"], RELEVANT) == pytest.approx(0.5)