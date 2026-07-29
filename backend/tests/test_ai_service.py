from unittest.mock import MagicMock, patch

import pytest

from app.ai.schemas import EmailDraftOut
from app.ai.service import AIServiceError, call_structured, _extract_json


def _fake_response(text: str):
    message = MagicMock()
    message.content = text
    choice = MagicMock()
    choice.message = message
    resp = MagicMock()
    resp.choices = [choice]
    return resp


def test_extract_json_handles_markdown_fences():
    raw = '```json\n{"subject": "Hi", "body": "Test"}\n```'
    data = _extract_json(raw)
    assert data == {"subject": "Hi", "body": "Test"}


@patch("app.ai.service._get_client")
def test_call_structured_success(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.return_value = _fake_response('{"subject": "Hi team", "body": "Body text"}')
    mock_get_client.return_value = client

    result = call_structured("system", "user", EmailDraftOut)
    assert isinstance(result, EmailDraftOut)
    assert result.subject == "Hi team"


@patch("app.ai.service._get_client")
def test_call_structured_retries_then_fails_on_invalid_json(mock_get_client):
    client = MagicMock()
    client.chat.completions.create.return_value = _fake_response("not valid json at all")
    mock_get_client.return_value = client

    with pytest.raises(AIServiceError):
        call_structured("system", "user", EmailDraftOut, max_retries=1)

    # Called once for the original attempt + once for the retry.
    assert client.chat.completions.create.call_count == 2


def test_call_structured_requires_api_key(monkeypatch):
    from app.config import get_settings

    get_settings.cache_clear()
    monkeypatch.setenv("AI_API_KEY", "")
    with pytest.raises(AIServiceError):
        call_structured("system", "user", EmailDraftOut)
    get_settings.cache_clear()
