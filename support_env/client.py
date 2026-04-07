from __future__ import annotations

import requests

from .models import StepResult, SupportAction, SupportState


class SupportTicketTriageClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def reset(self, task_id: str | None = None, seed: int | None = None) -> StepResult:
        response = requests.post(f"{self.base_url}/reset", json={"task_id": task_id, "seed": seed}, timeout=30)
        response.raise_for_status()
        return StepResult.model_validate(response.json())

    def step(self, action: SupportAction) -> StepResult:
        response = requests.post(f"{self.base_url}/step", json=action.model_dump(mode="json"), timeout=30)
        response.raise_for_status()
        return StepResult.model_validate(response.json())

    def state(self) -> SupportState:
        response = requests.get(f"{self.base_url}/state", timeout=30)
        response.raise_for_status()
        return SupportState.model_validate(response.json())
