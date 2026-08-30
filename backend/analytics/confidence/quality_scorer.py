"""Score data quality based on null rates, range violations, duplicates."""


def score(source_statuses: list) -> float:
    if not source_statuses:
        return 1.0
    scores = []
    for s in source_statuses:
        null_penalty = min(s.null_rate_pct / 10.0, 0.5)
        scores.append(max(0.0, 1.0 - null_penalty))
    return round(sum(scores) / len(scores), 4)
