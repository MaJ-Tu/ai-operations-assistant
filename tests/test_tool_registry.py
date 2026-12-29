
import pytest

from app.agents.tool_registry import (
    get_available_tools,
    execute_tool
)


def test_available_tools():
    tools = get_available_tools()

    names = [tool["name"] for tool in tools]

    assert "server_health" in names
    assert "health_analyzer" in names
    assert "metrics_analyzer" in names
    assert len(tools) == 3


def test_execute_health_analyzer():
    result = execute_tool("health_analyzer")

    assert "status" in result
    assert "findings" in result


def test_execute_metrics_analyzer():
    result = execute_tool("metrics_analyzer")

    assert result["status"] in ["completed", "insufficient_data"]

    if result["status"] == "completed":
        assert "findings" in result
        assert "recommendations" in result


def test_unknown_tool_rejected():
    with pytest.raises(ValueError):
        execute_tool("delete_files")


def test_tool_arguments_rejected():
    with pytest.raises(ValueError):
        execute_tool("health_analyzer", {"command": "rm -rf /"})


def test_invalid_arguments_type():
    with pytest.raises(ValueError):
        execute_tool("health_analyzer", ["invalid"])


def test_destructive_tools_are_not_registered():
    tools = get_available_tools()
    names = [tool["name"] for tool in tools]

    forbidden_tools = [
        "delete_files",
        "restart_server",
        "shutdown_server",
        "execute_command"
    ]

    for tool in forbidden_tools:
        assert tool not in names

