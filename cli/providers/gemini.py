import google.generativeai as genai
from .base import AIProvider

class GeminiProvider(AIProvider):
    def __init__(self, api_key=None, model="gemini-1.5-pro"):
        super().__init__(api_key)
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def generate(self, seed_markdown: str) -> dict:
        response = self.model.generate_content(
            f"Generate a JSON vulnerability report matching a strict schema based on the following seed:
{seed_markdown}"
        )
        return response.text
