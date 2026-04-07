---
title: Support Ticket Triage OpenEnv
emoji: 🎫
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 8000
pinned: false
---

# Support Ticket Triage OpenEnv

A complete, real-world OpenEnv-style environment where an agent learns to triage customer support tickets through the standard `step()` / `reset()` / `state()` API.

## Why this is a real-world environment

This environment simulates a common operations workflow used by SaaS and e-commerce support teams:

- inspect incoming tickets
- decide urgency
- route each ticket to the right internal team
- draft a useful customer-facing reply
- resolve the ticket queue efficiently

It is not a toy game. The agent is rewarded for making realistic support decisions with partial credit for progress.

## Included tasks

The environment ships with 3 graded tasks:

1. **easy_refund_delay** — single billing/refund issue
2. **medium_security_login** — higher-risk security incident
3. **hard_multi_ticket_queue** — three-ticket queue with competing urgency and routing needs

Each task scores from `0.0` to `1.0`.

## API

### `reset(task_id: Optional[str], seed: Optional[int]) -> StepResult`
Starts a new episode and returns the initial observation.

### `step(action: SupportAction) -> StepResult`
Applies one action and returns:

- typed observation
- scalar reward
- done flag
- info dict

### `state() -> SupportState`
Returns the full internal state for debugging, evaluation, and replay.

## Action space

`SupportAction` supports these action types:

- `inspect_ticket`
- `set_priority`
- `assign_team`
- `draft_response`
- `resolve_ticket`
- `advance_time`

Important typed fields:

- `ticket_id`
- `priority ∈ {low, medium, high, urgent}`
- `team ∈ {general, billing, tech, security, compliance}`
- `message`
- `hours`

## Observation space

Each `SupportObservation` contains:

- current task id and title
- natural-language objective
- visible inbox snapshot
- optionally revealed full body for the most recently inspected ticket
- remaining steps
- partial score
- last action summary

## Reward design

The reward is shaped by incremental score changes, so the agent receives partial progress signals rather than only terminal success.

Per ticket, the task grader assigns credit for:

- inspection
- correct priority
- correct team assignment
- reply quality via keyword coverage
- final resolution

The hard task also adds an ordering bonus for resolving the queue in the correct urgency order and may subtract penalty for SLA breaches.

## Project structure

```text
support-ticket-triage-env/
├── openenv.yaml
├── pyproject.toml
├── Dockerfile
├── requirements.txt
├── inference.py
├── README.md
├── support_env/
│   ├── __init__.py
│   ├── client.py
│   ├── env.py
│   ├── graders.py
│   ├── models.py
│   └── tasks.py
└── server/
    └── app.py
```

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
uvicorn server.app:app --reload --host 0.0.0.0 --port 8000
```

Then test:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/reset -H "Content-Type: application/json" -d '{"task_id": "easy_refund_delay", "seed": 7}'
```

## Baseline inference

The baseline agent is deterministic and reproducible.

```bash
python inference.py
```

Expected output shape:

```json
{
  "seed": 7,
  "tasks": [
    {"task_id": "easy_refund_delay", "score": 1.0},
    {"task_id": "medium_security_login", "score": 1.0},
    {"task_id": "hard_multi_ticket_queue", "score": 1.0}
  ],
  "average_score": 1.0
}
```

## Docker

Build and run locally:

```bash
docker build -t support-ticket-triage-env .
docker run -p 8000:8000 support-ticket-triage-env
```

## Hugging Face Spaces deployment

Create a Docker Space and push this repository.

### Option A: manual

1. Create a new **Docker** Space on Hugging Face.
2. Push this folder to the Space repository.
3. Hugging Face will build the image from `Dockerfile`.
4. Verify the Space:

```bash
curl https://YOUR-SPACE.hf.space/health
```

### Option B: OpenEnv CLI workflow

If you have the CLI installed:

```bash
pip install openenv-core[cli]
openenv validate --verbose
openenv push --repo-id YOUR_USERNAME/support-ticket-triage-env
```

OpenEnv environments are intended to be deployed to Hugging Face Spaces, and the OpenEnv docs say the framework standardizes `step()`, `reset()`, and `state()` interactions, while `openenv push` validates `openenv.yaml`, `pyproject.toml`, and `server/app.py` before deployment. citeturn936264view0turn234456search0

## Example usage in Python

```python
from support_env.env import SupportTicketTriageEnv
from support_env.models import SupportAction

env = SupportTicketTriageEnv(seed=7)
result = env.reset(task_id="easy_refund_delay")

result = env.step(SupportAction(action_type="inspect_ticket", ticket_id="T100"))
print(result.observation.focus_ticket_body)

result = env.step(SupportAction(action_type="set_priority", ticket_id="T100", priority="high"))
result = env.step(SupportAction(action_type="assign_team", ticket_id="T100", team="billing"))
result = env.step(SupportAction(action_type="draft_response", ticket_id="T100", message="Sorry about the duplicate charge. Billing is checking your refund ETA."))
result = env.step(SupportAction(action_type="resolve_ticket", ticket_id="T100"))

print(result.reward, result.done)
```

## Notes

- The implementation is deterministic under a fixed seed.
- The environment is lightweight enough for CPU-only Spaces.
- The grading logic is transparent and easy to extend for RL experiments.
