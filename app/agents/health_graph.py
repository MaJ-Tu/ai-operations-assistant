from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.tools.server_health import get_server_health
from app.agents.health_analyzer import analyze_server_health

class HealthState(TypedDict):
    server_report: dict
    analysis: dict
    recommendations: list
    final_response: str
def collect_server_health(state: HealthState):
    server_report = get_server_health()

    return {
        "server_report": server_report
    }
def analyze_health(state: HealthState):
    analysis = analyze_server_health(state["server_report"])

    return {
        "analysis": analysis
    }
def generate_recommendations(state: HealthState):
    recommendations = []

    for finding in state["analysis"]["findings"]:

        component = finding["component"]
        severity = finding["severity"]

        if component == "disk":
            recommendations.append(
                "Check large files and log files. "
                "Identify what is consuming disk space."
            )

        elif component == "memory":
            recommendations.append(
                "Identify processes consuming the most memory "
                "and investigate possible memory leaks."
            )

        elif component == "cpu":
            recommendations.append(
                "Identify processes with high CPU usage "
                "and investigate system load."
            )

        elif component == "sshd":
            recommendations.append(
                "Check SSH service status and investigate why it is inactive."
            )

        elif component == "firewalld":
            recommendations.append(
                "Verify firewall configuration and confirm that "
                "network access is properly protected."
            )

    if not recommendations:
        recommendations.append(
            "No immediate action required. Continue monitoring the server."
        )

    return {
        "recommendations": recommendations
    }
def decide_next_step(state: HealthState):

    status = state["analysis"]["status"]

    if status == "critical":
        return "critical"

    elif status == "warning":
        return "warning"

    else:
        return "healthy"

def healthy_response(state: HealthState):
    return {
        "final_response": "Server health is good. No action required."
    }


def warning_response(state: HealthState):
    return {
        "final_response": "Server has warnings. Review the findings."
    }


def critical_response(state: HealthState):
    return {
        "final_response": "Critical server issue detected. Immediate investigation required."
    }
def build_health_graph():
    graph = StateGraph(HealthState)

    graph.add_node("collect_server_health", collect_server_health)
    graph.add_node("analyze_health", analyze_health)
    graph.add_node("generate_recommendations", generate_recommendations)

    graph.add_node("healthy_response", healthy_response)
    graph.add_node("warning_response", warning_response)
    graph.add_node("critical_response", critical_response)

    graph.add_edge(START, "collect_server_health")
    graph.add_edge("collect_server_health", "analyze_health")
    graph.add_edge("analyze_health", "generate_recommendations")

    graph.add_conditional_edges(
        "generate_recommendations",
        decide_next_step,
        {
            "healthy": "healthy_response",
            "warning": "warning_response",
            "critical": "critical_response",
        }
    )

    graph.add_edge("healthy_response", END)
    graph.add_edge("warning_response", END)
    graph.add_edge("critical_response", END)

    return graph.compile()
def run_health_graph():
    health_graph = build_health_graph()

    initial_state = {
        "server_report": {},
        "analysis": {},
        "recommendations": [],
        "final_response": ""
    }

    result = health_graph.invoke(initial_state)

    return result
if __name__ == "__main__":
    result = run_health_graph()

    print("\nSERVER REPORT:")
    print(result["server_report"])

    print("\nHEALTH ANALYSIS:")
    print(result["analysis"])

    print("\nFINAL RESPONSE:")
    print(result["final_response"])

    print("\nRECOMMENDATIONS:")

    for recommendation in result["recommendations"]:
        print(f"- {recommendation}")
