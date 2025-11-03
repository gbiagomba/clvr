import os
from openai import OpenAI
from .base import AIProvider

class OpenAIProvider(AIProvider):
    def __init__(self, api_key=None, model="gpt-4o"):
        super().__init__(api_key)
        # Use environment variable if api_key not provided
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY environment variable or pass --api-key")
        self.client = OpenAI(api_key=self.api_key)
        self.model = model

    def generate(self, seed_markdown: str) -> dict:
        system_prompt = (
            "You are a security analyst AI. Based on the following Markdown seed, "
            "generate a vulnerability report that matches the specified JSON schema. "
            "Respond only with a valid JSON object."
        )
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": seed_markdown}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")
