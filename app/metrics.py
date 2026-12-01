"""Retrieval metrics. Pure functions: no database, no LLM."""


def unique_in_order(sources: list[str]) -> list[str]:
    """Several chunks can come from one source. Keep each source once, in ranked order."""
    seen, result = set(), []
    for s in sources:
        if s not in seen:
            seen.add(s)
            result.append(s)
    return result


def precision_at_k(retrieved: list[str], relevant: list[str]) -> float:
    """Of the sources returned, what share were relevant?"""
    sources = unique_in_order(retrieved)
    if not sources:
        return 0.0
    return len([s for s in sources if s in relevant]) / len(sources)


def recall_at_k(retrieved: list[str], relevant: list[str]) -> float:
    """Of the sources needed, what share were returned?"""
    if not relevant:
        return 0.0
    found = set(unique_in_order(retrieved)) & set(relevant)
    return len(found) / len(relevant)


def reciprocal_rank(retrieved: list[str], relevant: list[str]) -> float:
    """1 / rank of the first relevant source (0 if none came back)."""
    for rank, source in enumerate(unique_in_order(retrieved), start=1):
        if source in relevant:
            return 1 / rank
    return 0.0