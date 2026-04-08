from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from support_env.env import SupportTicketTriageEnv
from support_env.models import StepResult, SupportAction

app = FastAPI(title="Support Ticket Triage OpenEnv", version="1.0.0")
env = SupportTicketTriageEnv(seed=7)


class ResetRequest(BaseModel):
    task_id: str | None = None
    seed: int | None = None


@app.get("/")
def home() -> dict:
    return {"message": "OpenEnv running"}


@app.get("/health")
def health() -> dict:
    return {"status": "healthy"}


@app.post("/reset", response_model=StepResult)
def reset(req: ResetRequest | None = None):
    req = req or ResetRequest()
    return env.reset(task_id=req.task_id, seed=req.seed)


@app.post("/step", response_model=StepResult)
def step(action: SupportAction):
    try:
        return env.step(action)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/state")
def state():
    try:
        return env.state()
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/metadata")
def metadata():
    return {
        "name": "support-ticket-triage-env",
        "description": "OpenEnv-style customer support triage environment",
        "tasks": [
            "easy_refund_delay",
            "medium_security_login",
            "hard_multi_ticket_queue",
        ],
    }
