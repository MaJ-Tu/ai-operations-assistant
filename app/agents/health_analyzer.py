
from app.tools.server_health import get_server_health


def analyze_server_health(health=None):

    if health is None:
        health = get_server_health()

    findings = []

    # Disk analysis
    system = health["system"]

    disk_usage = (
        system["disk_used_gb"] / system["disk_total_gb"]
    ) * 100

    if disk_usage >= 90:
        findings.append({
            "severity": "critical",
            "component": "disk",
            "message": f"Disk usage is high: {disk_usage:.1f}%"
        })
    elif disk_usage >= 80:
        findings.append({
            "severity": "warning",
            "component": "disk",
            "message": f"Disk usage is elevated: {disk_usage:.1f}%"
        })

    # Memory analysis
    memory = health["memory"]

    if memory["usage_percent"] >= 90:
        findings.append({
            "severity": "critical",
            "component": "memory",
            "message": "Memory usage is critically high."
        })
    elif memory["usage_percent"] >= 80:
        findings.append({
            "severity": "warning",
            "component": "memory",
            "message": "Memory usage is elevated."
        })

    # CPU load analysis
    cpu = health["cpu"]

    if cpu["load_5min"] > cpu["cpu_count"] * 1.5:
        findings.append({
            "severity": "critical",
            "component": "cpu",
            "message": "CPU load is significantly above CPU count."
        })
    elif cpu["load_5min"] > cpu["cpu_count"]:
        findings.append({
            "severity": "warning",
            "component": "cpu",
            "message": "CPU load is above CPU count."
        })

    # SSH service analysis
    for service in health["services"]:
        if service["service"] == "sshd" and not service["active"]:
            findings.append({
                "severity": "critical",
                "component": "sshd",
                "message": "SSH service is not active."
            })

    # Firewall observation
    for service in health["services"]:
        if service["service"] == "firewalld" and not service["active"]:
            findings.append({
                "severity": "info",
                "component": "firewalld",
                "message": "Firewalld service is inactive. Check firewall configuration."
            })

    # Overall status
    if any(f["severity"] == "critical" for f in findings):
        status = "critical"
    elif any(f["severity"] == "warning" for f in findings):
        status = "warning"
    else:
        status = "healthy"

    return {
        "status": status,
        "findings": findings
    }


if __name__ == "__main__":
    import json

    result = analyze_server_health()

    print(json.dumps(result, indent=4))

