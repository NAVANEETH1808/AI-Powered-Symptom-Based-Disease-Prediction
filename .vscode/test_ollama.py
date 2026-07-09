print("STARTED")

import requests

url = "http://localhost:11434/api/generate"

data = {
    "model": "llama3",
    "prompt": "Patient has stomach pain and fever",
    "stream": False
}

response = requests.post(url, json=data)

print("STATUS:", response.status_code)

result = response.json()

print(result["response"])