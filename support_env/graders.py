from __future__ import annotations

from typing import Dict, List

from .models import SupportState


def _contains_keywords(text: str, keywords: List[str]) -> float:
    if not keywords:
        return 1.0
    text = text.lower()
    hits = sum(1 for kw in keywords if kw.lower() in text)
    return hits / len(keywords)


def _ticket_score(ticket: Dict, state: SupportState) -> float:
    ticket_id = ticket["ticket_id"]
    gold = ticket["gold"]
    current = next(t for t in state.inbox if t.ticket_id == ticket_id)

    score = 0.0
    if current.inspected:
        score += 0.15
    if current.priority and current.priority.value == gold["priority"]:
        score += 0.20
    if current.assigned_team and current.assigned_team.value == gold["team"]:
        score += 0.20

    response = state.drafted_responses.get(ticket_id, "")
    score += 0.25 * _contains_keywords(response, gold.get("response_keywords", []))

    if current.status == "resolved":
        score += 0.20

    return min(score, 1.0)


def evaluate_task(task_spec: Dict, state: SupportState) -> float:
    tickets = task_spec["tickets"]
    if not tickets:
        return 0.0

    avg_ticket_score = sum(_ticket_score(t, state) for t in tickets) / len(tickets)

    # Bonus for resolving the hard queue in sensible order.
    bonus = 0.0
    expected_order = task_spec.get("ordering_bonus")
    if expected_order:
        resolved_order = state.metadata.get("resolved_order", [])
        if resolved_order:
            correct_prefix = 0
            for actual, expected in zip(resolved_order, expected_order):
                if actual == expected:
                    correct_prefix += 1
                else:
                    break
            bonus = 0.1 * (correct_prefix / len(expected_order))

    # Penalty if time advanced excessively and SLA breaches occurred.
    penalty = 0.0
    breaches = state.metadata.get("sla_breaches", 0)
    if breaches:
        penalty += min(0.2, 0.05 * breaches)

    return max(0.0, min(1.0, avg_ticket_score + bonus - penalty))
