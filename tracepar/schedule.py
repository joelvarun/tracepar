"""Parallel scheduling via topological wave computation and critical path analysis."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from .trace import Trace, Step
from .deps import Dependency, analyze_dependencies, build_adjacency


@dataclass
class Schedule:
    """A parallel execution schedule derived from trace dependency analysis."""

    waves: list[list[str]]
    critical_path: list[str]
    critical_path_time_ms: float
    sequential_time_ms: float
    parallel_time_ms: float
    speedup: float
    num_dependencies: int
    max_parallelism: int

    def summary(self) -> str:
        lines = [
            f"Sequential time:   {self.sequential_time_ms:>10.0f} ms",
            f"Parallel time:     {self.parallel_time_ms:>10.0f} ms",
            f"Critical path:     {self.critical_path_time_ms:>10.0f} ms",
            f"Speedup:           {self.speedup:>10.2f}x",
            f"Dependencies:      {self.num_dependencies:>10d}",
            f"Waves:             {len(self.waves):>10d}",
            f"Max parallelism:   {self.max_parallelism:>10d}",
            f"Critical path:     {' -> '.join(self.critical_path)}",
        ]
        return "\n".join(lines)


def _compute_waves(trace: Trace, deps: list[Dependency]) -> list[list[str]]:
    """Compute parallel execution waves using Kahn's topological sort.

    Each wave contains steps that have no unresolved dependencies and
    can therefore execute concurrently.
    """
    _, reverse_adj = build_adjacency(trace, deps)
    in_degree = {s.id: len(reverse_adj[s.id]) for s in trace.steps}
    forward_adj, _ = build_adjacency(trace, deps)

    # Seed with zero-dependency steps, preserving original trace order
    ready = [s.id for s in trace.steps if in_degree[s.id] == 0]
    waves: list[list[str]] = []
    scheduled: set[str] = set()

    while ready:
        waves.append(list(ready))
        scheduled.update(ready)

        next_ready = []
        for sid in ready:
            for dependent in sorted(forward_adj[sid]):
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    next_ready.append(dependent)

        # Deduplicate while preserving order
        seen: set[str] = set()
        deduped: list[str] = []
        for sid in next_ready:
            if sid not in seen:
                seen.add(sid)
                deduped.append(sid)
        ready = deduped

    return waves


def _compute_critical_path(
    trace: Trace, deps: list[Dependency]
) -> tuple[list[str], float]:
    """Find the critical path (longest weighted path) through the DAG.

    Uses dynamic programming on the topological order.
    Returns (path_as_list_of_step_ids, total_time_ms).
    """
    step_map = {s.id: s for s in trace.steps}
    forward_adj, reverse_adj = build_adjacency(trace, deps)

    # Topological order via Kahn's algorithm
    in_degree = {s.id: len(reverse_adj[s.id]) for s in trace.steps}
    queue = [s.id for s in trace.steps if in_degree[s.id] == 0]
    topo: list[str] = []

    while queue:
        sid = queue.pop(0)
        topo.append(sid)
        for dep in sorted(forward_adj[sid]):
            in_degree[dep] -= 1
            if in_degree[dep] == 0:
                queue.append(dep)

    # Longest-path DP: dist[v] = longest path ending at v
    dist: dict[str, float] = {}
    pred: dict[str, str | None] = {}
    for sid in topo:
        dist[sid] = step_map[sid].duration_ms
        pred[sid] = None

    for sid in topo:
        for dep in forward_adj[sid]:
            candidate = dist[sid] + step_map[dep].duration_ms
            if candidate > dist[dep]:
                dist[dep] = candidate
                pred[dep] = sid

    # Trace back from the node with maximum distance
    end_node = max(topo, key=lambda sid: dist[sid])
    path: list[str] = []
    node: str | None = end_node
    while node is not None:
        path.append(node)
        node = pred[node]
    path.reverse()

    return path, dist[end_node]


def create_schedule(trace: Trace) -> Schedule:
    """Analyze a trace and produce an optimized parallel schedule.

    Returns a Schedule with wave groupings, critical path, and speedup metrics.
    """
    deps = analyze_dependencies(trace)
    waves = _compute_waves(trace, deps)
    critical_path, critical_path_time = _compute_critical_path(trace, deps)

    step_map = {s.id: s for s in trace.steps}
    sequential_time = trace.total_sequential_time

    # Parallel time = sum of the longest step in each wave
    parallel_time = sum(
        max(step_map[sid].duration_ms for sid in wave) for wave in waves
    )

    speedup = sequential_time / parallel_time if parallel_time > 0 else 1.0
    max_par = max(len(w) for w in waves) if waves else 1

    return Schedule(
        waves=waves,
        critical_path=critical_path,
        critical_path_time_ms=critical_path_time,
        sequential_time_ms=sequential_time,
        parallel_time_ms=parallel_time,
        speedup=speedup,
        num_dependencies=len(deps),
        max_parallelism=max_par,
    )
