import openai
from .base import AIProvider

class OpenAIProvider(AIProvider):
    def __init__(self, api_key=None, model="gpt-4o"):
        super().__init__(api_key)
        openai.api_key = api_key
        self.model = model

    def generate(self, seed_markdown: str) -> dict:
        system_prompt = (
            "You are a security analyst AI. Based on the following Markdown seed, "
            "generate a vulnerability report that matches the specified JSON schema. "
            "Respond only with a valid JSON object."
        )
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": seed_markdown}
            ],
            temperature=0.2
        )
        return response.choices[0].message.content
