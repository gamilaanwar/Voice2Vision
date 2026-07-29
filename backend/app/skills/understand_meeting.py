from app.ai.prompts.understand_meeting import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.ai.schemas import MeetingAnalysis
from app.ai.service import call_structured


def understand_meeting(transcript: str) -> MeetingAnalysis:
    """
    Skill 1 — Understand Meeting.
    Input: raw transcript text.
    Output: structured MeetingAnalysis (validated Pydantic model).
    """
    user_prompt = USER_PROMPT_TEMPLATE.format(transcript=transcript)
    return call_structured(SYSTEM_PROMPT, user_prompt, MeetingAnalysis)
