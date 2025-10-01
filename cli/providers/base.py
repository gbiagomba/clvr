class AIProvider:
    def __init__(self, api_key=None):
        self.api_key = api_key

    def generate(self, seed_markdown: str) -> dict:
        raise NotImplementedError("Subclasses must implement generate()")
