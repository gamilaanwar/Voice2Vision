from typing import List

from app.ai.prompts.write_follow_up_email import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.ai.schemas import EmailDraftOut
from app.ai.service import call_structured


def write_follow_up_email(
    summary: str,
    decisions: List[str],
    approved_items_json: str,
    open_items: List[str],
) -> EmailDraftOut:
    """
    Skill 3 — Write Follow-up Email.
    Input: meeting summary + APPROVED action items only.
    Output: EmailDraftOut (subject + body). Never sent automatically.
    """
    user_prompt = USER_PROMPT_TEMPLATE.format(
        summary=summary,
        decisions="\n".join(f"- {d}" for d in decisions) or "None recorded.",
        approved_items_json=approved_items_json,
        open_items="\n".join(f"- {q}" for q in open_items) or "None.",
    )
    return call_structured(SYSTEM_PROMPT, user_prompt, EmailDraftOut)
