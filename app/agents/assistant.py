import json
from app.agents.ollama_client import generate_local_response
from app.tools.server_health import get_server_health
from app.agents.health_analyzer import analyze_server_health
from app.tools.metrics_analyzer import analyze_metrics
from app.agents.llm_client import generate_ai_analysis


def run_agent(user_request):
    request = user_request.lower()

    # Historical metrics analysis
    if any(word in request for word in [
        "histor",
        "históri",
        "trend",
        "vývoj",
        "metrics",
        "metrik"
    ]):
        return {
            "selected_tool": "metrics_analyzer",
            "result": analyze_metrics()
        }

    # Current server health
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

    # General health analysis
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
def run_local_agent(user_request):
    request = user_request.lower()

    # Historical metrics analysis
    if any(word in request for word in [
        "histor",
        "históri",
        "trend",
        "vývoj",
        "metrics",
        "metrik"
    ]):
        selected_tool = "metrics_analyzer"
        tool_result = analyze_metrics()

    # Current server health analysis
    elif "stav" in request or "health" in request:
        if "analyzuj" in request or "analyze" in request:
            selected_tool = "health_analyzer"
            tool_result = analyze_server_health()
        else:
            selected_tool = "server_health"
            tool_result = get_server_health()

    # General health analysis
    elif "analyzuj" in request or "analyze" in request:
        selected_tool = "health_analyzer"
        tool_result = analyze_server_health()

    else:
        return {
            "selected_tool": None,
            "result": "I do not know how to handle this request yet."
        }

    # Prepare data for the local AI model
    prompt = f"""
    User request: {user_request}

    Selected tool: {selected_tool}

    Monitoring data:
    {json.dumps(tool_result, indent=4, ensure_ascii=False)}

    Explain the results to the user in Slovak.
    Use only the provided monitoring data.
    Do not invent measurements or server problems.
    Provide practical recommendations when appropriate.
    """

    ai_response = generate_local_response(prompt)

    return {
        "selected_tool": selected_tool,
        "tool_result": tool_result,
        "result": ai_response
    }
