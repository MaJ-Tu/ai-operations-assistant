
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
    assert len(tools) == 2


def test_execute_health_analyzer():
    result = execute_tool("health_analyzer")

    assert "status" in result
    assert "findings" in result


def test_unknown_tool_rejected():
    with pytest.raises(ValueError):
        execute_tool("delete_files")


def test_tool_arguments_rejected():
    with pytest.raises(ValueError):
        execute_tool("health_analyzer", {"command": "rm -rf /"})


def test_invalid_arguments_type():
    with pytest.raises(ValueError):
        execute_tool("health_analyzer", ["invalid"])

