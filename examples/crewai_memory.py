"""
CrewAI + BECOMER — persistent cross-session memory for AI agents.
pip install crewai becomer
"""
from crewai import Agent, Task, Crew
from becomer import Client
from typing import Optional


def make_crew_with_memory(api_key: str, user_id: Optional[str] = None) -> tuple:
    """
    Returns (crew, mem) — call mem.store() after crew.kickoff() to persist results.
    Pass user_id to isolate memory per end-user in multi-tenant apps.
    """
    mem = Client(api_key, user_id=user_id)

    researcher = Agent(
        role="Researcher",
        goal="Find accurate and relevant information",
        backstory="You are an expert researcher with access to user context.",
        verbose=True,
    )

    writer = Agent(
        role="Writer",
        goal="Write clear, helpful responses",
        backstory="You turn research findings into readable answers.",
        verbose=True,
    )

    return researcher, writer, mem


def run_with_memory(task_description: str, api_key: str, user_id: Optional[str] = None) -> str:
    mem = Client(api_key, user_id=user_id)

    # 1. Load relevant context from memory before the crew runs
    context = mem.recall(task_description, top_k=5)
    context_str = "\n".join(context) if context else "No prior context."

    researcher = Agent(
        role="Researcher",
        goal="Find accurate information using user context where relevant",
        backstory=f"You are an expert researcher. User context:\n{context_str}",
        verbose=True,
    )

    writer = Agent(
        role="Writer",
        goal="Write clear, helpful responses",
        backstory="You turn research findings into readable answers.",
        verbose=True,
    )

    task = Task(
        description=task_description,
        agent=researcher,
        expected_output="A clear, concise answer.",
    )

    crew = Crew(agents=[researcher, writer], tasks=[task], verbose=True)
    result = crew.kickoff()

    # 2. Store what was learned for next session
    mem.store(f"Task: {task_description} | Result: {str(result)[:300]}")

    return str(result)


if __name__ == "__main__":
    # Single user
    result = run_with_memory(
        "Research the best Python web frameworks for a startup",
        api_key="bk-your-api-key",
    )
    print(result)

    # Multi-tenant: isolated memory per end-user
    # result_alice = run_with_memory("...", api_key="bk-your-api-key", user_id="alice-123")
    # result_bob   = run_with_memory("...", api_key="bk-your-api-key", user_id="bob-456")
