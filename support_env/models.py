from __future__ import annotations

from enum import Enum
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class Team(str, Enum):
    general = "general"
    billing = "billing"
    tech = "tech"
    security = "security"
    compliance = "compliance"


class TicketView(BaseModel):
    ticket_id: str
    customer_name: str
    subject: str
    preview: str
    requested_outcome: str
    priority: Optional[Priority] = None
    assigned_team: Optional[Team] = None
    status: Literal["open", "resolved"] = "open"
    inspected: bool = False
    vip: bool = False
    hours_until_sla_breach: int


class SupportAction(BaseModel):
    action_type: Literal[
        "inspect_ticket",
        "set_priority",
        "assign_team",
        "draft_response",
        "resolve_ticket",
        "advance_time",
    ]
    ticket_id: Optional[str] = None
    priority: Optional[Priority] = None
    team: Optional[Team] = None
    message: Optional[str] = None
    hours: Optional[int] = Field(default=1, ge=1, le=24)


class SupportObservation(BaseModel):
    task_id: str
    task_title: str
    objective: str
    inbox: List[TicketView]
    focus_ticket_id: Optional[str] = None
    focus_ticket_body: Optional[str] = None
    allowed_actions: List[str]
    last_action_summary: str
    step_count: int
    remaining_steps: int
    partial_score: float = Field(ge=0.0, le=1.0)


class SupportState(BaseModel):
    episode_id: str
    task_id: str
    task_title: str
    objective: str
    step_count: int = 0
    max_steps: int = 12
    elapsed_hours: int = 0
    partial_score: float = 0.0
    done: bool = False
    info_message: str = ""
    inbox: List[TicketView]
    visible_ticket_bodies: dict[str, str] = Field(default_factory=dict)
    drafted_responses: dict[str, str] = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)


class StepResult(BaseModel):
    observation: SupportObservation
    reward: float
    done: bool
    info: dict = Field(default_factory=dict)
