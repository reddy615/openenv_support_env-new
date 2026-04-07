from __future__ import annotations

import json
from typing import Dict, List

from support_env.env import SupportTicketTriageEnv
from support_env.models import SupportAction
from support_env.tasks import TASKS


TEAM_MAP = {
    "easy_refund_delay": {"T100": "billing"},
    "medium_security_login": {"T210": "security"},
    "hard_multi_ticket_queue": {"T301": "tech", "T302": "compliance", "T303": "billing"},
}

PRIORITY_MAP = {
    "easy_refund_delay": {"T100": "high"},
    "medium_security_login": {"T210": "urgent"},
    "hard_multi_ticket_queue": {"T301": "urgent", "T302": "high", "T303": "medium"},
}

RESPONSE_MAP = {
    "T100": "I apologize for the duplicate charge issue. I am routing this to billing to confirm the refund and share the ETA.",
    "T210": "We will secure the account, investigate the suspicious session, revoke active sessions, and ask you to reset password immediately.",
    "T301": "We are investigating the export failure right away and will work to restore the audit export today before your audit.",
    "T302": "We will process your request to delete your account and personal data and will confirm once the privacy workflow is queued.",
    "T303": "Billing will reissue the invoice with the GST number and corrected company details.",
}


def plan_for_task(task_id: str) -> List[SupportAction]:
    order = [t["ticket_id"] for t in TASKS[task_id]["tickets"]]
    if task_id == "hard_multi_ticket_queue":
        order = ["T301", "T302", "T303"]

    actions: List[SupportAction] = []
    for ticket_id in order:
        actions.extend(
            [
                SupportAction(action_type="inspect_ticket", ticket_id=ticket_id),
                SupportAction(action_type="set_priority", ticket_id=ticket_id, priority=PRIORITY_MAP[task_id][ticket_id]),
                SupportAction(action_type="assign_team", ticket_id=ticket_id, team=TEAM_MAP[task_id][ticket_id]),
                SupportAction(action_type="draft_response", ticket_id=ticket_id, message=RESPONSE_MAP[ticket_id]),
                SupportAction(action_type="resolve_ticket", ticket_id=ticket_id),
            ]
        )
    return actions


def run_baseline(seed: int = 7) -> Dict:
    env = SupportTicketTriageEnv(seed=seed)
    summary = {"seed": seed, "tasks": []}

    for task_id in TASKS:
        result = env.reset(task_id=task_id, seed=seed)
        total_reward = 0.0
        actions = plan_for_task(task_id)

        for action in actions:
            result = env.step(action)
            total_reward += result.reward
            if result.done:
                break

        final_state = env.state()
        summary["tasks"].append(
            {
                "task_id": task_id,
                "title": final_state.task_title,
                "score": round(final_state.partial_score, 4),
                "steps_used": final_state.step_count,
                "done": final_state.done,
                "total_reward": round(total_reward, 4),
            }
        )

    summary["average_score"] = round(
        sum(task["score"] for task in summary["tasks"]) / len(summary["tasks"]), 4
    )
    return summary


if __name__ == "__main__":
    print(json.dumps(run_baseline(), indent=2))
