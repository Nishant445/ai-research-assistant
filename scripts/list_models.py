from google import genai

from app.config import settings


def main():
    api_key = settings.gemini_api_key.get_secret_value()

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    with genai.Client(api_key=api_key) as client:
        print("Available text generation models:\n")

        for model in client.models.list():
            actions = model.supported_actions or []

            if "generateContent" in actions:
                print(model.name)


if __name__ == "__main__":
    main()
