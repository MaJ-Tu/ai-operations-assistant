from unittest.mock import patch
from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_agent_health_graph_endpoint():
    fake_result = {
        "analysis": {
            "status": "healthy",
            "findings": []
        },
        "server_report": {
            "system": {},
            "memory": {},
            "cpu": {},
            "services": []
        },
    "recommendations": [
        "Verify firewall configuration."
    ],
        "final_response": "Server health is good. No action required."
    }

    with patch(
        "app.api.run_health_graph",
        return_value=fake_result
    ):
        response = client.get("/agent/health-graph")

    assert response.status_code == 200

    data = response.json()

    assert data["server_status"] == "healthy"
    assert data["server_report"] == fake_result["server_report"]
    assert data["analysis"] == fake_result["analysis"]
    assert data["final_response"] == fake_result["final_response"]
    assert data["recommendations"] == fake_result["recommendations"]
