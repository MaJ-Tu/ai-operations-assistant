import json
import logging
import requests

from app.agents.tool_registry import (
    get_ollama_tools,
    execute_tool
)

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are an autonomous Linux Operations Assistant.

Your task is to select the correct tool based on the user's request.

TOOL SELECTION RULES:

1. server_health:
   Use ONLY when the user asks to collect, retrieve or display
   current server information.
   Examples:
   - "Zisti aktuálny stav servera"
   - "Ukáž informácie o serveri"
   - "Zobraz CPU a RAM"

2. health_analyzer:
   Use when the user asks to analyze, evaluate, check or assess
   the current server health.
   Examples:
   - "Analyzuj aktuálny stav servera"
   - "Skontroluj zdravie servera"
   - "Vyhodnoť stav servera"

3. metrics_analyzer:
   Use when the user asks about historical metrics, trends
   or development over time.
   Examples:
   - "Analyzuj historický vývoj CPU a RAM"
   - "Porovnaj historické metriky"
   - "Vyhodnoť trendy"

IMPORTANT:
- The word "analyzuj" in a request about current server health
  means health_analyzer, not server_health.
- Never select server_health when health_analyzer is requested.
- Do not call tools for unrelated questions.
- Use only the available tools.
- Never invent monitoring data.
- All available tools take no arguments.
- Always call tools with an empty arguments object: {}.
- Never generate arguments such as metrics, CPU, Memory or limit.

After receiving tool results:
- Explain the results in clear Slovak.
- Use only facts from the tool output.
- Do not invent measurements, causes or problems.
- Distinguish facts from possible explanations.
- Give practical recommendations when appropriate.
"""


def run_ollama_agent(user_request):
    selected_tool = None
    tool_result = None

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    for iteration in range(5):

        payload = {
            "model": OLLAMA_MODEL,
            "messages": messages,
            "tools": get_ollama_tools(),
            "stream": False
        }

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()
        message = result["message"]

        # No tool call: return final AI response
        if not message.get("tool_calls"):
            return {
                "selected_tool": selected_tool,
                "tool_result": tool_result,
                "result": message.get("content", "")
            }

        messages.append(message)

        # Execute requested tools
        for tool_call in message["tool_calls"]:

            function = tool_call["function"]
            tool_name = function["name"]
            arguments = function.get("arguments", {})

            logger.info("Ollama selected tool: %s", tool_name)

         
            logger.info(
                "Ollama tool arguments: tool=%r, arguments=%r,type=%s",
                tool_name,
                arguments,
                type(arguments).__name__
            )
            selected_tool = tool_name

            tool_result = execute_tool(
                tool_name,
                arguments
            )

            messages.append({
                "role": "tool",
                "content": json.dumps(
                    tool_result,
                    ensure_ascii=False
                )
            })

    raise RuntimeError("Maximum agent iterations exceeded.")
