import requests
import json

url = "http://localhost:11434/api/chat"

tools = [
    {
        "type": "function",
        "function": {
            "name": "server_health",
            "description": "Collect current Linux server health information.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "health_analyzer",
            "description": "Analyze Linux server health and identify problems.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "metrics_analyzer",
            "description": "Analyze historical CPU, RAM and disk metrics.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

payload = {
    "model": "qwen2.5:3b",
    "messages": [
        {
            "role": "system",
            "content": (
                "You are a Linux Operations Assistant. "
                "Select the appropriate tool for the user's request. "
                "Use health_analyzer for analyzing current server health. "
                "Use server_health for collecting current server data. "
                "Use metrics_analyzer for historical metrics."
            )
        },
        {
            "role": "user",
            "content": "Analyzuj historický vývoj CPU a RAM."
        }
    ],
    "tools": tools,
    "stream": False
}

response = requests.post(
    url,
    json=payload,
    timeout=120
)

response.raise_for_status()

result = response.json()

print(json.dumps(result["message"], indent=4, ensure_ascii=False))
