def pick(jobs, available, remaining):
    """Pick a job from the queue based on priority and constraints.

    Args:
        jobs: list of dicts with keys: id, priority, cost, state
        available: boolean indicating if scheduling is available
        remaining: remaining capacity (must fit job's cost)

    Returns:
        Job id (str) or None if no eligible job found

    Selection rules:
        - Only queued state jobs are eligible
        - Cost must be non-negative integer
        - Job cost must fit within remaining (cost <= remaining)
        - Higher priority wins; equal priority preserves input order
        - Input is not modified
    """
    if not available:
        return None

    # Filter eligible jobs: queued state, non-negative integer cost, fits remaining
    # Track index for stable ordering on priority ties
    eligible = []
    for idx, job in enumerate(jobs):
        # Must be queued state
        if job.get('state') != 'queued':
            continue

        # Cost must exist and be a non-negative integer (not bool)
        cost = job.get('cost')
        if isinstance(cost, bool) or not isinstance(cost, int) or cost < 0:
            continue

        # Job must fit within remaining capacity (cost <= remaining)
        if cost > remaining:
            continue

        eligible.append((idx, job))

    if not eligible:
        return None

    # Select best: higher priority wins, then earlier index (input order) for ties
    best_idx, best_job = max(eligible, key=lambda x: (x[1]['priority'], -x[0]))

    return best_job['id']
