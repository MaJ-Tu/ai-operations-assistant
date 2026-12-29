
from app.database.metrics_db import get_metrics


def analyze_metrics(limit=20):
    """
    Analyze historical server metrics.
    """

    metrics = get_metrics(limit)

    if len(metrics) < 2:
        return {
            "status": "insufficient_data",
            "message": "Not enough historical data for analysis.",
            "recommendations": []
        }

    first = metrics[0]
    latest = metrics[-1]

    findings = []
    recommendations = []

    # Analyze CPU load
    if latest["cpu_load_5min"] > first["cpu_load_5min"]:
        findings.append("CPU load has increased.")
    elif latest["cpu_load_5min"] < first["cpu_load_5min"]:
        findings.append("CPU load has decreased.")
    else:
        findings.append("CPU load is stable.")
    
        # Analyze CPU utilization
    cpu_change = (
        latest["cpu_utilization_percent"]
        - first["cpu_utilization_percent"]
    )

    if cpu_change > 20:
        findings.append(
            "CPU utilization has increased significantly."
        )
        recommendations.append(
            "Investigate processes consuming CPU resources."
        )
    elif cpu_change < -20:
        findings.append(
            "CPU utilization has decreased significantly."
        )
    else:
        findings.append(
            "CPU utilization is relatively stable."
        )
    
    # Analyze memory usage
    memory_change = (
        latest["memory_usage_percent"]
        - first["memory_usage_percent"]
    )

    if memory_change > 5:
        findings.append("Memory usage has increased significantly.")
        recommendations.append(
            "Investigate processes consuming memory."
        )
    elif memory_change < -5:
        findings.append("Memory usage has decreased.")
    else:
        findings.append("Memory usage is relatively stable.")

    # Analyze disk usage
    disk_usage = latest["disk_usage_percent"]

    if disk_usage >= 90:
        findings.append("Disk usage is critical.")
        recommendations.append(
            "Free disk space or expand storage."
        )
    elif disk_usage >= 80:
        findings.append("Disk usage is high.")
        recommendations.append(
            "Monitor disk usage and investigate large files."
        )

    return {
        "status": "completed",
        "samples_analyzed": len(metrics),
        "findings": findings,
        "recommendations": recommendations
    }

