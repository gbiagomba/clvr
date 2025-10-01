import anthropic
from .base import AIProvider

class ClaudeProvider(AIProvider):
    def __init__(self, api_key=None, model="claude-3-opus-20240229"):
        super().__init__(api_key)
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def generate(self, seed_markdown: str) -> dict:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            temperature=0.2,
            messages=[
                {"role": "user", "content": seed_markdown}
            ]
        )
        return response.content[0].text
