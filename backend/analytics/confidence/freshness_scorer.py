"""Score data freshness: 1.0 = perfectly fresh, 0.0 = extremely stale."""


def score(source_statuses: list) -> float:
    if not source_statuses:
        return 1.0
    scores = []
    for s in source_statuses:
        if s.is_stale:
            ratio = s.staleness_minutes / max(s.sla_minutes, 1)
            scores.append(max(0.0, 1.0 - (ratio - 1.0) * 0.3))
        else:
            scores.append(1.0)
    return round(sum(scores) / len(scores), 4)
