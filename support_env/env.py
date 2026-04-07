from __future__ import annotations

import copy
import random
import uuid
from typing import Optional

from .graders import evaluate_task
from .models import Priority, StepResult, SupportAction, SupportObservation, SupportState, Team, TicketView
from .tasks import TASKS


class SupportTicketTriageEnv:
    """A deterministic, real-world OpenEnv-style environment for customer support triage."""

    def __init__(self, seed: int = 7):
        self.rng = random.Random(seed)
        self.seed = seed
        self._state: Optional[SupportState] = None
        self._task_spec: Optional[dict] = None

    def reset(self, task_id: Optional[str] = None, seed: Optional[int] = None) -> StepResult:
        if seed is not None:
            self.seed = seed
            self.rng = random.Random(seed)

        if task_id is None:
            task_id = self.rng.choice(list(TASKS.keys()))
        if task_id not in TASKS:
            raise ValueError(f"Unknown task_id: {task_id}")

        self._task_spec = copy.deepcopy(TASKS[task_id])
        tickets = []
        bodies = {}
        for raw in self._task_spec["tickets"]:
            tickets.append(
                TicketView(
                    ticket_id=raw["ticket_id"],
                    customer_name=raw["customer_name"],
                    subject=raw["subject"],
                    preview=raw["preview"],
                    requested_outcome=raw["requested_outcome"],
                    vip=raw["vip"],
                    hours_until_sla_breach=raw["hours_until_sla_breach"],
                )
            )
            bodies[raw["ticket_id"]] = raw["body"]

        self._state = SupportState(
            episode_id=str(uuid.uuid4()),
            task_id=task_id,
            task_title=self._task_spec["title"],
            objective=self._task_spec["objective"],
            max_steps=self._task_spec["max_steps"],
            inbox=tickets,
            visible_ticket_bodies={},
            metadata={"resolved_order": [], "sla_breaches": 0, "action_history": []},
        )
        self._state.metadata["all_bodies"] = bodies

        obs = self._make_observation(last_action_summary="Environment reset. Inbox loaded.")
        return StepResult(observation=obs, reward=0.0, done=False, info={"task_id": task_id})

    def state(self) -> SupportState:
        if self._state is None:
            raise RuntimeError("Environment has not been reset().")
        return self._state

    def step(self, action: SupportAction) -> StepResult:
        if self._state is None or self._task_spec is None:
            raise RuntimeError("Environment has not been reset().")
        if self._state.done:
            return StepResult(
                observation=self._make_observation("Episode already complete."),
                reward=0.0,
                done=True,
                info={"message": "Episode already complete."},
            )

        prev_score = evaluate_task(self._task_spec, self._state)
        self._state.step_count += 1
        summary = self._apply_action(action)
        self._tick_time_if_needed(action)
        new_score = evaluate_task(self._task_spec, self._state)
        self._state.partial_score = new_score

        reward = round(new_score - prev_score, 4)
        if reward == 0 and "invalid" in summary.lower():
            reward = -0.05
        elif reward == 0 and action.action_type == "advance_time":
            reward = -0.02

        self._state.done = self._is_done()
        if self._state.done and self._all_resolved():
            reward = round(reward + 0.1, 4)
            summary += " Queue cleared."

        obs = self._make_observation(last_action_summary=summary)
        info = {"score": new_score, "episode_id": self._state.episode_id}
        return StepResult(observation=obs, reward=reward, done=self._state.done, info=info)

    # Internal helpers
    def _find_ticket(self, ticket_id: Optional[str]) -> Optional[TicketView]:
        if ticket_id is None:
            return None
        return next((t for t in self._state.inbox if t.ticket_id == ticket_id), None)

    def _apply_action(self, action: SupportAction) -> str:
        self._state.metadata["action_history"].append(action.model_dump())

        if action.action_type == "advance_time":
            hours = action.hours or 1
            self._state.elapsed_hours += hours
            return f"Advanced time by {hours} hour(s)."

        ticket = self._find_ticket(action.ticket_id)
        if ticket is None:
            return "Invalid action: ticket_id not found."

        if action.action_type == "inspect_ticket":
            ticket.inspected = True
            self._state.visible_ticket_bodies[ticket.ticket_id] = self._state.metadata["all_bodies"][ticket.ticket_id]
            return f"Inspected {ticket.ticket_id}. Full ticket body revealed."

        if action.action_type == "set_priority":
            if action.priority is None:
                return "Invalid action: missing priority."
            ticket.priority = Priority(action.priority)
            return f"Set priority for {ticket.ticket_id} to {ticket.priority.value}."

        if action.action_type == "assign_team":
            if action.team is None:
                return "Invalid action: missing team."
            ticket.assigned_team = Team(action.team)
            return f"Assigned {ticket.ticket_id} to {ticket.assigned_team.value}."

        if action.action_type == "draft_response":
            if not action.message:
                return "Invalid action: missing response message."
            self._state.drafted_responses[ticket.ticket_id] = action.message.strip()
            return f"Saved draft response for {ticket.ticket_id}."

        if action.action_type == "resolve_ticket":
            if ticket.status == "resolved":
                return f"{ticket.ticket_id} is already resolved."
            ticket.status = "resolved"
            self._state.metadata["resolved_order"].append(ticket.ticket_id)
            return f"Resolved {ticket.ticket_id}."

        return "Invalid action: unsupported action_type."

    def _tick_time_if_needed(self, action: SupportAction) -> None:
        # Passive SLA countdown after every action.
        for t in self._state.inbox:
            t.hours_until_sla_breach -= 1
            if t.hours_until_sla_breach == 0 and t.status != "resolved":
                self._state.metadata["sla_breaches"] += 1

    def _all_resolved(self) -> bool:
        return all(t.status == "resolved" for t in self._state.inbox)

    def _is_done(self) -> bool:
        if self._state.step_count >= self._state.max_steps:
            return True
        if self._all_resolved():
            return True
        return False

    def _make_observation(self, last_action_summary: str) -> SupportObservation:
        focus_ticket_id = None
        focus_ticket_body = None
        if self._state.visible_ticket_bodies:
            focus_ticket_id = list(self._state.visible_ticket_bodies.keys())[-1]
            focus_ticket_body = self._state.visible_ticket_bodies[focus_ticket_id]

        return SupportObservation(
            task_id=self._state.task_id,
            task_title=self._state.task_title,
            objective=self._state.objective,
            inbox=self._state.inbox,
            focus_ticket_id=focus_ticket_id,
            focus_ticket_body=focus_ticket_body,
            allowed_actions=[
                "inspect_ticket",
                "set_priority",
                "assign_team",
                "draft_response",
                "resolve_ticket",
                "advance_time",
            ],
            last_action_summary=last_action_summary,
            step_count=self._state.step_count,
            remaining_steps=max(0, self._state.max_steps - self._state.step_count),
            partial_score=round(self._state.partial_score, 4),
        )
