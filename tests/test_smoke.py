from support_env.env import SupportTicketTriageEnv
from support_env.models import SupportAction


def test_reset_and_step():
    env = SupportTicketTriageEnv(seed=7)
    result = env.reset(task_id="easy_refund_delay")
    assert result.observation.task_id == "easy_refund_delay"
    result = env.step(SupportAction(action_type="inspect_ticket", ticket_id="T100"))
    assert "Full ticket body revealed" in result.observation.last_action_summary
