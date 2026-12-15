
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from app.agents.health_analyzer import analyze_server_health

load_dotenv()


def generate_mock_analysis(report):
    """
    Generate a simulated AI response without calling an API.
    """

    status = report["status"]
    findings = report["findings"]

    if status == "critical":
        summary = "Server has critical issues that require attention."
    elif status == "warning":
        summary = "Server has warnings that should be investigated."
    else:
        summary = "Server is operating normally."

    if findings:
        details = "\n".join(
            f"- [{item['severity'].upper()}] "
            f"{item['component']}: {item['message']}"
            for item in findings
        )
    else:
        details = "No issues detected."

    return (
        "[MOCK RESPONSE - NO REAL AI MODEL USED]\n\n"
        f"Overall status: {status.upper()}\n\n"
        f"{summary}\n\n"
        f"Findings:\n{details}"
    )


def generate_ai_analysis(report):
    """
    Send a health report to an LLM or use mock mode.
    """

    mode = os.getenv("LLM_MODE", "mock").lower()

    if mode == "mock":
        return generate_mock_analysis(report)

    if mode == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL")

        if not api_key:
            raise ValueError("OPENAI_API_KEY is not configured.")

        if not model:
            raise ValueError("OPENAI_MODEL is not configured.")

        client = OpenAI(api_key=api_key)

        response = client.responses.create(
            model=model,
            instructions=(
                "You are a Linux operations assistant. "
                "Analyze the server health report. "
                "Explain the current status, identify risks "
                "and recommend safe diagnostic steps. "
                "Never claim that you have executed any action. "
                "Do not recommend unnecessary changes."
            ),
            input=json.dumps(report, indent=2)
        )

        return response.output_text

    raise ValueError(f"Unsupported LLM mode: {mode}")


if __name__ == "__main__":

    health_report = analyze_server_health()

    analysis = generate_ai_analysis(health_report)

    print("\n=== AI OPERATIONS ASSISTANT ===\n")
    print(analysis)

