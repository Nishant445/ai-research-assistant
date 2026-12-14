import json

from app.agents.planner import planner_node
from app.workflows.state import ResearchState


def main():

    topic = input("Enter your research topic: ").strip()

    state: ResearchState = {
        "topic": topic,
    }

    print("\nGenerating research plan...\n")

    result = planner_node(state)

    plan = result["plan"]

    print("=" * 70)
    print("RESEARCH PLAN")
    print("=" * 70)

    print(f"\nTopic: {plan.topic}")
    print(f"Objective: {plan.objective}")
    print(f"Total tasks: {len(plan.tasks)}")

    for index, task in enumerate(
        plan.tasks,
        start=1,
    ):

        print(f"\nTask {index}: {task.title}")
        print(f"Search query: {task.query}")
        print(f"Objective: {task.objective}")
        print("-" * 70)

    print("\nSTRUCTURED JSON OUTPUT\n")

    print(
        json.dumps(
            plan.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False,
        )
    )

    print(f"\nStatus: {result['status']}")


if __name__ == "__main__":
    main()
