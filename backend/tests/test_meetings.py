from unittest.mock import patch

from app.ai.schemas import ActionPlan, ActionPlanItem, MeetingAnalysis


def _fake_analysis():
    return MeetingAnalysis(
        title="Test Meeting",
        summary="A short test meeting summary.",
        main_topics=["presentation", "campaign launch"],
        participants=[{"name": "Sarah"}, {"name": "John"}],
        decisions=[{"decision": "Prepare the presentation", "stated_by": "Sarah", "confidence": 0.9, "evidence": []}],
        action_items=[
            {
                "task": "Prepare client presentation first draft",
                "owner": "John",
                "owner_status": "explicit",
                "deadline": "Thursday",
                "deadline_status": "explicit",
                "priority": "High",
                "confidence": 0.9,
                "missing_information": [],
                "conflicts": [],
                "evidence": [{"speaker": "John", "quote": "I can prepare the first draft"}],
            }
        ],
        dependencies=[],
        conflicts=[
            {
                "description": "Campaign launch date unclear",
                "statement_1": "Friday",
                "statement_1_speaker": "John",
                "statement_2": "Monday",
                "statement_2_speaker": "Sarah",
            }
        ],
        missing_information=[
            {"category": "unanswered_question", "description": "Final campaign launch date needs confirmation."}
        ],
    )


def _fake_plan():
    return ActionPlan(
        items=[
            ActionPlanItem(
                task="Prepare client presentation first draft",
                owner="John",
                owner_status="explicit",
                deadline="Thursday",
                deadline_status="explicit",
                priority="High",
                confidence=0.9,
                missing_information=[],
                conflicts=[],
                evidence=[{"speaker": "John", "quote": "I can prepare the first draft"}],
            )
        ]
    )


TRANSCRIPT = """Sarah: We need to prepare the client presentation for next week's meeting.
John: I can prepare the first draft.
Sarah: Great. Please send it to me by Thursday."""


@patch("app.agents.workflow.create_action_plan")
@patch("app.agents.workflow.understand_meeting")
def test_submit_transcript_runs_full_pipeline(mock_understand, mock_plan, client):
    mock_understand.return_value = _fake_analysis()
    mock_plan.return_value = _fake_plan()

    resp = client.post("/api/meetings/transcript", json={"transcript": TRANSCRIPT, "title": "Sync"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ready"
    assert body["title"] in ("Sync", "Test Meeting")


def test_submit_empty_transcript_rejected(client):
    resp = client.post("/api/meetings/transcript", json={"transcript": "   "})
    assert resp.status_code == 400


@patch("app.agents.workflow.create_action_plan")
@patch("app.agents.workflow.understand_meeting")
def test_analysis_and_actions_created(mock_understand, mock_plan, client):
    mock_understand.return_value = _fake_analysis()
    mock_plan.return_value = _fake_plan()

    resp = client.post("/api/meetings/transcript", json={"transcript": TRANSCRIPT})
    meeting_id = resp.json()["id"]

    analysis_resp = client.get(f"/api/meetings/{meeting_id}/analysis")
    assert analysis_resp.status_code == 200
    data = analysis_resp.json()
    assert len(data["action_items"]) == 1
    assert data["action_items"][0]["status"] == "Pending Approval"
    assert len(data["conflicts"]) == 1
    assert data["conflicts"][0]["status"] == "Unresolved"
    assert len(data["missing_information"]) == 1


@patch("app.agents.workflow.create_action_plan")
@patch("app.agents.workflow.understand_meeting")
def test_evidence_linking(mock_understand, mock_plan, client):
    mock_understand.return_value = _fake_analysis()
    mock_plan.return_value = _fake_plan()

    resp = client.post("/api/meetings/transcript", json={"transcript": TRANSCRIPT})
    meeting_id = resp.json()["id"]

    analysis_resp = client.get(f"/api/meetings/{meeting_id}/analysis")
    action = analysis_resp.json()["action_items"][0]
    assert len(action["evidence"]) >= 1
    assert action["evidence"][0]["speaker"] == "John"
