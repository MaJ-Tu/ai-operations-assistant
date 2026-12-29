import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "qwen2.5:3b",
    "messages": [
        {
            "role": "user",
            "content": "Vysvetli po slovensky, čo je Linux server monitoring."
        }
    ],
    "stream": False
}

response = requests.post(
    url,
    json=payload,
    timeout=120
)

response.raise_for_status()

result = response.json()

print("\nOdpoveď lokálneho AI modelu:\n")
print(result["message"]["content"])
