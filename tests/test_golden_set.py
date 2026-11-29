import json
from collections import Counter
from pathlib import Path

import pytest

from app import config
from app.loaders import load_all

GOLDEN = config.ROOT_DIR / "data" / "golden" / "golden_set.json"
CATEGORIES = {"factual", "numeric", "out_of_scope", "ambiguous"}


@pytest.fixture(scope="module")
def golden():
    return json.loads(GOLDEN.read_text(encoding="utf-8"))


def test_golden_file_has_expected_size(golden):
    assert len(golden) == 52


def test_every_entry_has_required_fields(golden):
    required = {"id", "category", "question", "expected_answer", "expected_sources", "reviewed"}
    missing = [e.get("id", "?") for e in golden if not required <= e.keys()]
    assert missing == []


def test_ids_are_unique(golden):
    dupes = [i for i, n in Counter(e["id"] for e in golden).items() if n > 1]
    assert dupes == []


def test_categories_are_valid(golden):
    bad = [e["id"] for e in golden if e["category"] not in CATEGORIES]
    assert bad == []


def test_no_duplicate_questions(golden):
    dupes = [q for q, n in Counter(e["question"].strip().lower() for e in golden).items() if n > 1]
    assert dupes == []


def test_expected_sources_exist(golden):
    known = {d.metadata["source"] for d in load_all()}
    unknown = [(e["id"], s) for e in golden for s in e["expected_sources"] if s not in known]
    assert unknown == []