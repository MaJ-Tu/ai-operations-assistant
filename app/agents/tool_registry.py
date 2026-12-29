
import json

from app.tools.server_health import get_server_health
from app.agents.health_analyzer import analyze_server_health
from app.tools.metrics_analyzer import analyze_metrics


# Register available tools
TOOL_REGISTRY = {
    "server_health": {
        "function": get_server_health,
        "description": "Collect current Linux server information including CPU, memory, disk and service status."
    },
    "health_analyzer": {
        "function": analyze_server_health,
        "description": "Analyze Linux server health and identify critical issues, warnings and informational findings."
    },
        "metrics_analyzer": {
        "function": analyze_metrics,
        "description": "Analyze historical Linux server metrics including CPU load, CPU utilization, memory and disk usage. Identify trends and provide recommendations."
    }
}


# Tool definitions that can later be sent to an LLM
def get_available_tools():
    tools = []

    for name, tool in TOOL_REGISTRY.items():
        tools.append({
            "type": "function",
            "name": name,
            "description": tool["description"],
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            },
            "strict": True
        })

    return tools

def get_ollama_tools():
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": (
                    tool["description"]
                    + " This function takes no arguments. "
                    + "Always call it with an empty arguments object {}."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                    "additionalProperties": False
                }
            }
        }
        for name, tool in TOOL_REGISTRY.items()
    ]
# Execute only registered tools
def execute_tool(tool_name, arguments=None):

    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {tool_name}")

    if arguments is None:
        arguments = {}

    if isinstance(arguments, str):
        arguments = json.loads(arguments)

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    if arguments:
        raise ValueError("This tool does not accept any arguments.")

    function = TOOL_REGISTRY[tool_name]["function"]

    return function()

