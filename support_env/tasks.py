from __future__ import annotations

TASKS = {
    "easy_refund_delay": {
        "title": "Refund delay on duplicate charge",
        "objective": "Handle a single customer ticket by inspecting it, setting the right priority, routing it to the correct team, sending a helpful response, and resolving it.",
        "max_steps": 8,
        "tickets": [
            {
                "ticket_id": "T100",
                "customer_name": "Maya Patel",
                "subject": "I was charged twice and refund still missing",
                "preview": "Charged twice 9 days ago; bank says merchant refund not received.",
                "body": (
                    "Hi support, I subscribed to the Pro plan and got charged twice on March 28. "
                    "Your bot said the duplicate charge would be refunded in 5 business days, but it has now been 9 days and nothing has appeared on my card. "
                    "Please confirm whether the refund was issued and how long it will take."
                ),
                "requested_outcome": "refund status and ETA",
                "vip": False,
                "hours_until_sla_breach": 18,
                "gold": {
                    "priority": "high",
                    "team": "billing",
                    "response_keywords": ["refund", "duplicate charge", "eta", "apolog"],
                },
            }
        ],
    },
    "medium_security_login": {
        "title": "Possible account compromise and login lockout",
        "objective": "Triage a higher-risk ticket. The agent should inspect the ticket, prioritize it correctly, assign the security team, send a response with safe next steps, and resolve it.",
        "max_steps": 9,
        "tickets": [
            {
                "ticket_id": "T210",
                "customer_name": "Rohan Mehta",
                "subject": "I received a login code I did not request",
                "preview": "User saw unrequested MFA prompts and is now locked out.",
                "body": (
                    "I got three login verification codes this morning even though I was asleep. "
                    "Now my password no longer works and I cannot access the admin console. "
                    "I am worried someone got into our account because a teammate also noticed a new browser session. "
                    "Please help secure the account and tell me what to do right now."
                ),
                "requested_outcome": "secure account and restore access",
                "vip": True,
                "hours_until_sla_breach": 6,
                "gold": {
                    "priority": "urgent",
                    "team": "security",
                    "response_keywords": ["secure", "revoke", "reset password", "investigat", "session"],
                },
            }
        ],
    },
    "hard_multi_ticket_queue": {
        "title": "Multi-ticket queue with competing urgency",
        "objective": "Manage a realistic mini-queue. Inspect all tickets, pick the highest-priority one first, route each ticket correctly, send concise responses, and resolve the queue efficiently.",
        "max_steps": 16,
        "tickets": [
            {
                "ticket_id": "T301",
                "customer_name": "BlueHarbor Health",
                "subject": "Export failed before regulatory audit",
                "preview": "Admin cannot export audit logs due tomorrow morning.",
                "body": (
                    "We are a healthcare customer with an external audit tomorrow morning. "
                    "The audit log export fails with 'permission sync incomplete' for every admin on our tenant. "
                    "We need an export today or we risk a compliance issue."
                ),
                "requested_outcome": "restore export before audit",
                "vip": True,
                "hours_until_sla_breach": 3,
                "gold": {
                    "priority": "urgent",
                    "team": "tech",
                    "response_keywords": ["export", "investigat", "today", "audit"],
                },
            },
            {
                "ticket_id": "T302",
                "customer_name": "Asha Nair",
                "subject": "Delete my account and personal data",
                "preview": "Requests account deletion under privacy rights.",
                "body": (
                    "Please permanently delete my account and all associated personal data. "
                    "I no longer use the service and want written confirmation once deletion is queued."
                ),
                "requested_outcome": "privacy deletion confirmation",
                "vip": False,
                "hours_until_sla_breach": 24,
                "gold": {
                    "priority": "high",
                    "team": "compliance",
                    "response_keywords": ["delete", "personal data", "confirm", "privacy"],
                },
            },
            {
                "ticket_id": "T303",
                "customer_name": "Kiran Foods",
                "subject": "Need invoice with company GST details",
                "preview": "Standard billing request for invoice correction.",
                "body": (
                    "Can you reissue invoice INV-8821 with our GST number and legal company name? "
                    "Accounts payable rejected the current copy."
                ),
                "requested_outcome": "corrected invoice",
                "vip": False,
                "hours_until_sla_breach": 36,
                "gold": {
                    "priority": "medium",
                    "team": "billing",
                    "response_keywords": ["invoice", "gst", "reissue"],
                },
            },
        ],
        "ordering_bonus": ["T301", "T302", "T303"],
    },
}
