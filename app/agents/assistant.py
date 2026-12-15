
from app.tools.server_health import get_server_health
from app.agents.health_analyzer import analyze_server_health
from app.agents.llm_client import generate_ai_analysis


def run_agent(user_request):
    request = user_request.lower()

    if "stav" in request or "health" in request:
        if "analyzuj" in request or "analyze" in request:
            report = analyze_server_health()
            return {
                "selected_tool": "health_analyzer",
                "result": generate_ai_analysis(report)
            }

        return {
            "selected_tool": "server_health",
            "result": get_server_health()
        }

    if "analyzuj" in request or "analyze" in request:
        report = analyze_server_health()
        return {
            "selected_tool": "health_analyzer",
            "result": generate_ai_analysis(report)
        }

    return {
        "selected_tool": None,
        "result": "I do not know how to handle this request yet."
    }

