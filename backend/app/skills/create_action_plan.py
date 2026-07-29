from app.ai.prompts.create_action_plan import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.ai.schemas import ActionPlan, MeetingAnalysis
from app.ai.service import call_structured


def create_action_plan(analysis: MeetingAnalysis) -> ActionPlan:
    """
    Skill 2 — Create Action Plan.
    Input: MeetingAnalysis.
    Output: structured ActionPlan. Every item starts as "Pending Approval".
    """
    user_prompt = USER_PROMPT_TEMPLATE.format(
        meeting_analysis_json=analysis.model_dump_json(indent=2)
    )
    return call_structured(SYSTEM_PROMPT, user_prompt, ActionPlan)
