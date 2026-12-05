# Block-02: Router

## Purpose

Implement a task routing function `route(task, providers)` that selects the best provider for a given task from a list of available providers.

## Files

- `router.py` - Contains the `route` function implementation
- `test_router.py` - Unit tests for the router function (23 tests)
- `README.md` - This file

## Implementation Details

The `route` function:

1. Takes a task string and a list of provider dictionaries
2. Each provider has:
   - `id`: unique identifier
   - `capabilities`: list of task types the provider can handle
   - `rating`: numerical rating (higher is better)
   - `blocked_tasks`: list of tasks the provider is blocked from handling
3. Filters out providers that:
   - Cannot handle the task (task not in capabilities)
   - Are blocked for this specific task
4. Selects the provider with the highest rating
5. On rating ties, prefers the provider appearing earlier in the list
6. Returns `None` if no suitable provider exists

## Test Coverage

23 test cases covering:
- Basic routing logic
- Blocked provider exclusion
- Empty provider list
- Missing keys handling
- Rating tie-breaking
- Edge cases (negative ratings, None ratings, case sensitivity)
- Complex scenarios

All 23 tests pass.
