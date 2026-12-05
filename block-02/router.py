from typing import Any


def route(task: Any, providers: list[dict]) -> str | None:
    """Route a task to the best available provider.

    Selection rules:
        - Exclude providers that cannot fulfill the task
        - Exclude providers that are blocked for this task
        - Among remaining providers, pick the one with the highest rating
        - If ratings are equal, prefer the provider that appears earlier in the list
        - Return None if no provider can fulfill the task
    """
    eligible = []

    for idx, provider in enumerate(providers):
        capabilities = provider.get("capabilities", [])
        blocked_tasks = provider.get("blocked_tasks", [])

        if task in blocked_tasks:
            continue

        if not capabilities or task not in capabilities:
            continue

        eligible.append((idx, provider))

    if not eligible:
        return None

    best_idx, best_provider = max(
        eligible,
        key=lambda x: (x[1].get("rating", 0), -x[0]),
    )

    return best_provider["id"]
