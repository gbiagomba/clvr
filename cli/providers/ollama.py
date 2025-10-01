import requests
import json
from .base import AIProvider

class OllamaProvider(AIProvider):
    def __init__(self, model="llama3", host="http://localhost:11434"):
        self.model = model
        self.host = host

    def generate(self, seed_markdown: str) -> dict:
        payload = {
            "model": self.model,
            "prompt": (
                "Generate a JSON vulnerability report based on the following Markdown seed. "
                "The JSON must strictly follow the provided schema.

"
                + seed_markdown
            ),
            "stream": False
        }
        response = requests.post(f"{self.host}/api/generate", json=payload)
        return json.loads(response.json()["response"])
