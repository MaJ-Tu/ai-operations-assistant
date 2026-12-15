
from app.agents import health_analyzer


def create_test_report():
    """Create a simulated healthy server report."""

    return {
        "system": {
            "hostname": "test-server",
            "operating_system": "Linux",
            "architecture": "x86_64",
            "cpu_count": 4,
            "disk_total_gb": 20,
            "disk_used_gb": 5,
            "disk_free_gb": 15,
        },
        "memory": {
            "total_gb": 16,
            "used_gb": 4,
            "available_gb": 12,
            "usage_percent": 25,
        },
        "cpu": {
            "load_1min": 0.1,
            "load_5min": 0.5,
            "load_15min": 0.8,
            "cpu_count": 4,
        },
        "services": [
            {
                "service": "sshd",
                "status": "active",
                "active": True,
            },
            {
                "service": "firewalld",
                "status": "active",
                "active": True,
            },
            {
                "service": "podman",
                "status": "inactive",
                "active": False,
            },
        ],
    }


def test_healthy_server(monkeypatch):
    report = create_test_report()

    monkeypatch.setattr(
        health_analyzer,
        "get_server_health",
        lambda: report
    )

    result = health_analyzer.analyze_server_health()

    assert result["status"] == "healthy"
    assert result["findings"] == []


def test_high_memory_usage(monkeypatch):
    report = create_test_report()
    report["memory"]["usage_percent"] = 95

    monkeypatch.setattr(
        health_analyzer,
        "get_server_health",
        lambda: report
    )

    result = health_analyzer.analyze_server_health()

    assert result["status"] == "critical"


def test_high_disk_usage(monkeypatch):
    report = create_test_report()
    report["system"]["disk_used_gb"] = 17

    monkeypatch.setattr(
        health_analyzer,
        "get_server_health",
        lambda: report
    )

    result = health_analyzer.analyze_server_health()

    assert result["status"] == "warning"


def test_ssh_service_inactive(monkeypatch):
    report = create_test_report()
    report["services"][0]["active"] = False
    report["services"][0]["status"] = "inactive"

    monkeypatch.setattr(
        health_analyzer,
        "get_server_health",
        lambda: report
    )

    result = health_analyzer.analyze_server_health()

    assert result["status"] == "critical"


def test_firewall_inactive(monkeypatch):
    report = create_test_report()
    report["services"][1]["active"] = False
    report["services"][1]["status"] = "inactive"

    monkeypatch.setattr(
        health_analyzer,
        "get_server_health",
        lambda: report
    )

    result = health_analyzer.analyze_server_health()

    assert result["status"] == "healthy"
    assert any(
        finding["component"] == "firewalld"
        for finding in result["findings"]
    )

