import os
import google.generativeai as genai
from .base import AIProvider

class GeminiProvider(AIProvider):
    def __init__(self, api_key=None, model="gemini-1.5-pro"):
        super().__init__(api_key)
        # Use environment variable if api_key not provided
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("Google API key not provided. Set GOOGLE_API_KEY environment variable or pass --api-key")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model)

    def generate(self, seed_markdown: str) -> dict:
        try:
            response = self.model.generate_content(
                f"Generate a JSON vulnerability report matching a strict schema based on the following seed:\n{seed_markdown}"
            )
            return response.text
        except Exception as e:
            raise RuntimeError(f"Google Gemini API error: {str(e)}")
