from unittest.mock import patch

from app.agents.health_graph import run_health_graph


def run_graph_with_status(status):

    fake_report = {
        "system": {},
        "memory": {},
        "cpu": {},
        "services": []
    }

    fake_analysis = {
        "status": status,
        "findings": []
    }

    with patch(
        "app.agents.health_graph.get_server_health",
        return_value=fake_report
    ), patch(
        "app.agents.health_graph.analyze_server_health",
        return_value=fake_analysis
    ):
        return run_health_graph()


def test_healthy_graph():
    result = run_graph_with_status("healthy")

    assert result["final_response"] == (
        "Server health is good. No action required."
    )


def test_warning_graph():
    result = run_graph_with_status("warning")

    assert result["final_response"] == (
        "Server has warnings. Review the findings."
    )


def test_critical_graph():
    result = run_graph_with_status("critical")

    assert result["final_response"] == (
        "Critical server issue detected. Immediate investigation required."
    )
