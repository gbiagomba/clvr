import os
import requests
import json
from .base import AIProvider

class OllamaProvider(AIProvider):
    def __init__(self, model="llama3", host=None):
        # Use environment variable if host not provided
        self.host = host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.model = model

    def generate(self, seed_markdown: str) -> dict:
        payload = {
            "model": self.model,
            "prompt": (
                "Generate a JSON vulnerability report based on the following Markdown seed. "
                "The JSON must strictly follow the provided schema.\n\n"
                + seed_markdown
            ),
            "stream": False
        }
        try:
            response = requests.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            return json.loads(response.json()["response"])
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ollama API error: {str(e)}")
        except (KeyError, json.JSONDecodeError) as e:
            raise RuntimeError(f"Failed to parse Ollama response: {str(e)}")
