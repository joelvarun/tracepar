#!/usr/bin/env python3
"""tracepar demo: analyze example agent traces and generate comparison charts.

Runs dependency analysis on five realistic agent traces, computes parallel
schedules, simulates execution, and outputs a before/after latency chart
to docs/before_after.png.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from tracepar import Trace, analyze_dependencies, create_schedule
from tracepar.simulate import simulate_sequential, simulate_parallel
from tracepar.viz import plot_before_after, plot_gantt
from examples.traces import (
    web_research_trace,
    data_pipeline_trace,
    code_review_trace,
    ml_experiment_trace,
    deployment_trace,
)


def analyze_trace(trace_data: dict) -> dict:
    """Analyze a single trace and return metrics."""
    trace = Trace.from_dict(trace_data)
    schedule = create_schedule(trace)
    deps = analyze_dependencies(trace)

    seq_events, seq_total = simulate_sequential(trace)
    par_events, par_total = simulate_parallel(trace, schedule)

    return {
        "name": trace.name,
        "steps": len(trace.steps),
        "dependencies": len(deps),
        "waves": len(schedule.waves),
        "max_parallelism": schedule.max_parallelism,
        "sequential_ms": seq_total,
        "parallel_ms": par_total,
        "speedup": seq_total / par_total if par_total > 0 else 1.0,
        "critical_path": schedule.critical_path,
        "trace": trace,
        "schedule": schedule,
        "seq_events": seq_events,
        "par_events": par_events,
    }


def main():
    print("=" * 70)
    print("tracepar: Dependency-Aware Parallel Scheduling for Agent Traces")
    print("=" * 70)
    print()

    traces = [
        web_research_trace(),
        data_pipeline_trace(),
        code_review_trace(),
        ml_experiment_trace(),
        deployment_trace(),
    ]

    results = []
    for trace_data in traces:
        r = analyze_trace(trace_data)
        results.append(r)

        print(f"[{r['name']}]")
        print(f"  Steps:           {r['steps']}")
        print(f"  Dependencies:    {r['dependencies']}")
        print(f"  Parallel waves:  {r['waves']}")
        print(f"  Max parallelism: {r['max_parallelism']}")
        print(f"  Sequential:      {r['sequential_ms']:.0f} ms")
        print(f"  Parallel:        {r['parallel_ms']:.0f} ms")
        print(f"  Speedup:         {r['speedup']:.2f}x")
        print(f"  Critical path:   {' -> '.join(r['critical_path'])}")
        print()

    # Aggregate stats
    avg_speedup = sum(r["speedup"] for r in results) / len(results)
    max_speedup = max(r["speedup"] for r in results)
    total_saved = sum(r["sequential_ms"] - r["parallel_ms"] for r in results)

    print("-" * 70)
    print(f"Average speedup:     {avg_speedup:.2f}x")
    print(f"Maximum speedup:     {max_speedup:.2f}x")
    print(f"Total time saved:    {total_saved:.0f} ms across all traces")
    print("-" * 70)
    print()

    # Generate charts
    os.makedirs("docs", exist_ok=True)

    chart_data = [
        {
            "name": r["name"],
            "sequential_ms": r["sequential_ms"],
            "parallel_ms": r["parallel_ms"],
            "speedup": r["speedup"],
        }
        for r in results
    ]

    print("Generating before/after chart...")
    plot_before_after(chart_data, "docs/before_after.png")

    # Generate Gantt for the most interesting trace (highest parallelism)
    best = max(results, key=lambda r: r["max_parallelism"])
    print(f"Generating Gantt chart for '{best['name']}'...")
    plot_gantt(
        best["trace"],
        best["seq_events"],
        best["par_events"],
        best["sequential_ms"],
        best["parallel_ms"],
        "docs/gantt_example.png",
    )

    print()
    print("Done. Charts written to docs/")


if __name__ == "__main__":
    main()
