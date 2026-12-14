from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.config import settings

T = TypeVar("T", bound=BaseModel)


class LLMService:
    def __init__(self):

        api_key = settings.gemini_api_key.get_secret_value()

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        if not settings.gemini_model:
            raise ValueError("GEMINI_MODEL is not configured.")

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=60000,
                retry_options=types.HttpRetryOptions(
                    attempts=5,
                    initial_delay=2.0,
                    max_delay=30.0,
                    exp_base=2.0,
                    jitter=1.0,
                    http_status_codes=[
                        408,
                        500,
                        502,
                        503,
                        504,
                    ],
                ),
            ),
        )

        self.model = settings.gemini_model

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.2,
    ) -> str:

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            ),
        )

        if not response.text:
            raise RuntimeError("The LLM returned an empty response.")

        return response.text.strip()

    def generate_structured(
        self,
        prompt: str,
        response_schema: type[T],
        system_instruction: str | None = None,
        temperature: float = 0.2,
    ) -> T:

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=response_schema,
            ),
        )

        if not response.text:
            raise RuntimeError("The LLM returned an empty response.")

        return response_schema.model_validate_json(response.text)

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
