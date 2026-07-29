from unittest.mock import patch

from app.ai.schemas import ActionPlan, ActionPlanItem, MeetingAnalysis

TRANSCRIPT = "Sarah: We need to prepare the client presentation.\nJohn: I can prepare the first draft by Thursday."


def _analysis():
    return MeetingAnalysis(
        summary="Test summary",
        action_items=[
            {
                "task": "Prepare first draft",
                "owner": "John",
                "owner_status": "explicit",
                "deadline": "Thursday",
                "deadline_status": "explicit",
                "priority": "High",
                "confidence": 0.9,
                "evidence": [{"speaker": "John", "quote": "I can prepare the first draft"}],
            }
        ],
    )


def _plan():
    return ActionPlan(
        items=[
            ActionPlanItem(
                task="Prepare first draft",
                owner="John",
                owner_status="explicit",
                deadline="Thursday",
                deadline_status="explicit",
                priority="High",
                confidence=0.9,
                evidence=[{"speaker": "John", "quote": "I can prepare the first draft"}],
            )
        ]
    )


def _create_meeting_and_get_action_id(client):
    with patch("app.agents.workflow.understand_meeting", return_value=_analysis()), patch(
        "app.agents.workflow.create_action_plan", return_value=_plan()
    ):
        resp = client.post("/api/meetings/transcript", json={"transcript": TRANSCRIPT})
    meeting_id = resp.json()["id"]
    actions = client.get(f"/api/meetings/{meeting_id}/actions").json()
    return meeting_id, actions[0]["id"]


def test_action_approve(client):
    _, action_id = _create_meeting_and_get_action_id(client)
    resp = client.post(f"/api/actions/{action_id}/approve")
    assert resp.status_code == 200
    assert resp.json()["status"] == "Approved"


def test_action_reject(client):
    _, action_id = _create_meeting_and_get_action_id(client)
    resp = client.post(f"/api/actions/{action_id}/reject")
    assert resp.status_code == 200
    assert resp.json()["status"] == "Rejected"


def test_action_edit_marks_human_edited(client):
    _, action_id = _create_meeting_and_get_action_id(client)
    resp = client.patch(f"/api/actions/{action_id}", json={"owner": "Maya"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["owner"] == "Maya"
    assert body["human_edited"] == "true"
    assert body["owner_status"] == "explicit"


def _create_draft(client, meeting_id):
    with patch("app.skills.write_follow_up_email.call_structured") as mock_call:
        from app.ai.schemas import EmailDraftOut

        mock_call.return_value = EmailDraftOut(subject="Follow up", body="Hi team, ...")
        resp = client.post(f"/api/meetings/{meeting_id}/email/draft")
    return resp.json()["id"]


def test_unapproved_email_cannot_be_sent(client):
    """SECURITY: Unapproved email -> Gmail sending MUST fail."""
    meeting_id, action_id = _create_meeting_and_get_action_id(client)
    client.post(f"/api/actions/{action_id}/approve")

    draft_id = _create_draft(client, meeting_id)

    resp = client.post(f"/api/emails/{draft_id}/send")
    assert resp.status_code == 403


def test_email_send_requires_recipient_and_approval(client):
    meeting_id, action_id = _create_meeting_and_get_action_id(client)
    client.post(f"/api/actions/{action_id}/approve")

    draft_id = _create_draft(client, meeting_id)

    # No recipient yet -> approval should fail
    resp = client.post(f"/api/emails/{draft_id}/approve")
    assert resp.status_code == 400

    client.patch(f"/api/emails/{draft_id}", json={"to": "team@example.com"})
    resp = client.post(f"/api/emails/{draft_id}/approve")
    assert resp.status_code == 200

    with patch("app.api.email.send_email") as mock_send:
        mock_send.return_value = {"simulated": True, "message_id": "test-id", "provider": "gmail"}
        send_resp = client.post(f"/api/emails/{draft_id}/send")
    assert send_resp.status_code == 200
    assert send_resp.json()["status"] == "Sent"
    assert send_resp.json()["simulated"] == "true"


def test_multiple_email_drafts_can_be_sent_independently(client):
    """A meeting can have more than one follow-up email, each sent to different recipients."""
    meeting_id, action_id = _create_meeting_and_get_action_id(client)
    client.post(f"/api/actions/{action_id}/approve")

    draft_1 = _create_draft(client, meeting_id)
    draft_2 = _create_draft(client, meeting_id)
    assert draft_1 != draft_2

    client.patch(f"/api/emails/{draft_1}", json={"to": "team@example.com"})
    client.patch(f"/api/emails/{draft_2}", json={"to": "client@example.com"})

    client.post(f"/api/emails/{draft_1}/approve")
    client.post(f"/api/emails/{draft_2}/approve")

    with patch("app.api.email.send_email") as mock_send:
        mock_send.return_value = {"simulated": True, "message_id": "test-id", "provider": "gmail"}
        resp_1 = client.post(f"/api/emails/{draft_1}/send")
        resp_2 = client.post(f"/api/emails/{draft_2}/send")
    assert resp_1.status_code == 200
    assert resp_2.status_code == 200

    drafts = client.get(f"/api/meetings/{meeting_id}/email").json()
    assert len(drafts) == 2
    assert {d["to"] for d in drafts} == {"team@example.com", "client@example.com"}
