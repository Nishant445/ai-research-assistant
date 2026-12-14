from pydantic import BaseModel

from app.services.llm_service import LLMService


class ResearchPlanTest(BaseModel):
    topic: str
    tasks: list[str]


def main():

    with LLMService() as llm:

        print("Testing text generation...\n")

        result = llm.generate_text(
            prompt=(
                "Explain Retrieval-Augmented Generation " "in three concise sentences."
            ),
            system_instruction=("You are a professional AI research assistant."),
        )

        print(result)

        print("\nTesting structured generation...\n")

        plan = llm.generate_structured(
            prompt=(
                "Create exactly three research tasks for "
                "the topic Artificial Intelligence in Healthcare."
            ),
            response_schema=ResearchPlanTest,
        )

        print(plan.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
