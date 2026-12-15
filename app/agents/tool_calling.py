
import json
import os
import logging
logger = logging.getLogger(__name__)

from dotenv import load_dotenv
from openai import OpenAI

from app.agents.tool_registry import (
    get_available_tools,
    execute_tool
)

load_dotenv()


def run_agent_with_tools(user_request):
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    if not model:
        raise ValueError("OPENAI_MODEL is not configured.")

    client = OpenAI(api_key=api_key)
    logger.info("Agent started processing a request.")
    tools = get_available_tools()

    instructions = (
        "You are a Linux operations assistant. "
        "Use the available tools to answer server monitoring questions. "
        "Never invent server metrics. "
        "Only use registered tools. "
        "Never perform system modifications."
    )

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=user_request,
        tools=tools,
        parallel_tool_calls=False
    )

    # Allow up to 5 rounds of tool calling
    for _ in range(5):

        function_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # No more tool calls: return the final AI answer
        if not function_calls:
            logger.info("Agent finished processing the request.")
            return response.output_text

        tool_outputs = []

        for call in function_calls:
            logger.info("Agent selected tool: %s", call.name)

            try:
                result = execute_tool(
                    call.name,
                    call.arguments
                )

                logger.info("Tool executed successfully: %s", call.name)

            except (ValueError, json.JSONDecodeError) as error:
                logger.warning(
                    "Tool execution rejected: %s. Reason: %s",
                    call.name,
                    error
                )
                result = {"error": str(error)}

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result)
            })

        # Send tool results back to the model
        response = client.responses.create(
            model=model,
            instructions=instructions,
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
            parallel_tool_calls=False
        )

    raise RuntimeError("Maximum tool-calling iterations reached.")

