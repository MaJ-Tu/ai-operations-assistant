from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.agents.tool_calling import run_agent_with_tools


def test_agent_executes_tool_and_returns_final_answer(monkeypatch):
    # Nastavíme fiktívne API údaje.
    monkeypatch.setenv("OPENAI_API_KEY", "fake-api-key")
    monkeypatch.setenv("OPENAI_MODEL", "fake-model")

    # Simulujeme odpoveď modelu, ktorý požaduje nástroj.
    tool_call_response = SimpleNamespace(
        id="response_1",
        output=[
            SimpleNamespace(
                type="function_call",
                name="health_analyzer",
                arguments="{}",
                call_id="call_123"
            )
        ]
    )

    # Simulujeme finálnu odpoveď modelu.
    final_response = SimpleNamespace(
        id="response_2",
        output=[],
        output_text="Server is healthy."
    )

    with patch("app.agents.tool_calling.OpenAI") as mock_openai:
        with patch(
            "app.agents.tool_calling.execute_tool",
            return_value={"status": "healthy", "findings": []}
        ) as mock_execute:

            mock_client = mock_openai.return_value
            mock_client.responses.create.side_effect = [
                tool_call_response,
                final_response
            ]

            result = run_agent_with_tools("Analyze server health")

    assert result == "Server is healthy."

    # Overíme, že sa nástroj naozaj vykonal.
    mock_execute.assert_called_once_with("health_analyzer", "{}")

    # Model musel dostať dve požiadavky:
    # prvú na výber nástroja a druhú s výsledkom nástroja.
    assert mock_client.responses.create.call_count == 2


def test_agent_returns_answer_without_tool_call(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fake-api-key")
    monkeypatch.setenv("OPENAI_MODEL", "fake-model")

    normal_response = SimpleNamespace(
        id="response_1",
        output=[],
        output_text="Hello! How can I help?"
    )

    with patch("app.agents.tool_calling.OpenAI") as mock_openai:
        mock_client = mock_openai.return_value
        mock_client.responses.create.return_value = normal_response

        result = run_agent_with_tools("Hello")

    assert result == "Hello! How can I help?"
    assert mock_client.responses.create.call_count == 1


def test_agent_rejects_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_MODEL", "fake-model")

    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        run_agent_with_tools("Analyze server health")
def test_agent_logs_tool_execution(monkeypatch, caplog):
    import logging

    monkeypatch.setenv("OPENAI_API_KEY", "fake-api-key")
    monkeypatch.setenv("OPENAI_MODEL", "fake-model")

    tool_call_response = SimpleNamespace(
        id="response_1",
        output=[
            SimpleNamespace(
                type="function_call",
                name="health_analyzer",
                arguments="{}",
                call_id="call_123"
            )
        ]
    )

    final_response = SimpleNamespace(
        id="response_2",
        output=[],
        output_text="Server is healthy."
    )

    with patch("app.agents.tool_calling.OpenAI") as mock_openai:
        with patch(
            "app.agents.tool_calling.execute_tool",
            return_value={"status": "healthy", "findings": []}
        ):
            mock_client = mock_openai.return_value
            mock_client.responses.create.side_effect = [
                tool_call_response,
                final_response
            ]

            with caplog.at_level(
                logging.INFO,
                logger="app.agents.tool_calling"
            ):
                run_agent_with_tools("Analyze server health")

    assert "Agent started processing a request." in caplog.text
    assert "Agent selected tool: health_analyzer" in caplog.text
    assert "Tool executed successfully: health_analyzer" in caplog.text
    assert "Agent finished processing the request." in caplog.text
