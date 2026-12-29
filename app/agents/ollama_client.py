import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"


def generate_local_response(prompt):

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a professional Linux Operations Engineer. "
                    "You analyze server monitoring data. "
                    "Always answer in clear and grammatically correct Slovak. "
                    "Use only facts explicitly present in the provided data. "
                    "Never invent causes, measurements, services or problems. "
                    "Clearly distinguish between measured facts and possible explanations. "
                    "If the cause of an issue is unknown, explicitly say so. "
                    "Do not recommend actions when no problem was detected. "
                    "Keep answers concise and technically accurate. "

)
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.RequestException as error:
        return f"Local AI service error: {error}"
