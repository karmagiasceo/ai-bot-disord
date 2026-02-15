from google import genai
from config import GEMINI_API_KEY

class GeminiClient:
    def __init__(self):
        self.client = genai.Client(
            http_options={"api_version": "v1beta"},
            api_key=GEMINI_API_KEY,
        )

    @property
    def aio(self):
        return self.client.aio
