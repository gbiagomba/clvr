import os
import anthropic
from .base import AIProvider

class ClaudeProvider(AIProvider):
    def __init__(self, api_key=None, model="claude-3-5-sonnet-20241022"):
        super().__init__(api_key)
        # Use environment variable if api_key not provided
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key not provided. Set ANTHROPIC_API_KEY environment variable or pass --api-key")
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model

    def generate(self, seed_markdown: str) -> dict:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.2,
                messages=[
                    {"role": "user", "content": seed_markdown}
                ]
            )
            return response.content[0].text
        except Exception as e:
            raise RuntimeError(f"Anthropic API error: {str(e)}")
