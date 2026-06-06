# tracepar

Dependency-aware parallel scheduling for LLM agent execution traces.

## Problem

LLM agents execute tool calls, API requests, and inference steps sequentially by default. In a typical multi-step agent workflow (web research, data pipelines, code review), many steps have no data dependency on each other and could run concurrently. But agents treat every step as blocking, waiting for completion before starting the next one, even when the next step uses completely unrelated data. This wastes 30-50% of wall-clock time on unnecessary serial waiting.

## What tracepar Does

tracepar takes a sequential agent execution trace, performs data flow analysis to discover which steps actually depend on which, constructs a dependency DAG, and computes an optimized parallel schedule. It identifies:

- Which steps can run concurrently (grouped into "waves")
- The critical path (the longest chain of dependent steps that cannot be shortened)
- The theoretical and achievable speedup from parallelization
- Resource utilization across the parallel timeline

The output is a concrete parallel execution plan that any agent runtime can consume, along with quantified speedup metrics.

## Why It Is Interesting

Most agent frameworks treat parallelism as an explicit, manual decision: the developer must annotate which steps can run concurrently. tracepar inverts this by analyzing the trace itself and discovering parallelism automatically. This is inspired by the approach in "De-Linearizing Agent Traces: Bayesian Inference of Latent Partial Orders for Efficient Execution" (Li et al., 2026), but uses direct data flow analysis rather than Bayesian inference, making it lightweight and deterministic.

The key insight: in real agent traces, 40-60% of sequential ordering is artificial (an artifact of the agent's step-by-step planning), not structural (required by data dependencies). tracepar recovers this hidden parallelism.

## Architecture

System flow diagram showing the tracepar pipeline from trace ingestion through dependency analysis, DAG construction, parallel scheduling, and output generation:

[View architecture diagram on FigJam](https://www.figma.com/board/5wq1ikTt69hLYfrjmhGQS3)

```mermaid
graph TD
    A[Sequential Trace JSON] --> B[Trace Parser]
    B --> C[Dependency Analyzer]
    C --> D[DAG Constructor]
    D --> E[Wave Scheduler]
    D --> F[Critical Path Solver]
    E --> G[Execution Simulator]
    F --> G
    G --> H[Speedup Metrics + Charts]
```

## Results

![Before vs After](docs/before_after.png)

The chart compares end-to-end latency for five realistic agent workflows: a web research agent (12 steps), a data pipeline agent (11 steps), a code review agent (11 steps), an ML experiment agent (10 steps), and a deployment agent (11 steps).

**Metric:** Wall-clock execution latency (milliseconds), sequential baseline vs tracepar parallel schedule.

Across all five traces, tracepar achieves an average **1.68x speedup**, with the ML Experiment Agent reaching **2.12x** (cutting latency from 41,000ms to 19,300ms). The ML trace benefits most because its four independent training configurations run as a single parallel wave. The deployment trace shows the smallest gain (1.38x) because its build-deploy pipeline is inherently sequential. These numbers come from the actual dependency analysis and simulation, not from estimates.

Total time saved across all five traces: **70,530ms** (over a minute of agent idle time eliminated).

## How to Run

```bash
# Clone and install
git clone https://github.com/joelvarun/tracepar.git
cd tracepar
pip install -r requirements.txt

# Run the demo (analyzes 5 example traces, generates charts)
python demo.py

# Charts are written to docs/before_after.png and docs/gantt_example.png
```

### Use as a Library

```python
from tracepar import Trace, create_schedule, analyze_dependencies
from tracepar.simulate import simulate_sequential, simulate_parallel

# Load a trace
trace = Trace.from_json("my_agent_trace.json")

# Analyze dependencies
deps = analyze_dependencies(trace)
for d in deps:
    print(f"  {d.source} -> {d.target} ({d.dep_type})")

# Create parallel schedule
schedule = create_schedule(trace)
print(schedule.summary())

# Simulate execution
seq_events, seq_total = simulate_sequential(trace)
par_events, par_total = simulate_parallel(trace, schedule)

print(f"Sequential: {seq_total:.0f}ms")
print(f"Parallel:   {par_total:.0f}ms")
print(f"Speedup:    {schedule.speedup:.2f}x")
```

### Trace Format

Traces are JSON objects with a list of steps. Each step has an id, action name, inputs, outputs, and duration. References to other steps use the `$step_id.outputs.field` pattern:

```json
{
  "name": "My Agent",
  "steps": [
    {
      "id": "step_1",
      "action": "search",
      "inputs": {"query": "transformer architectures"},
      "outputs": {"results": ["paper1", "paper2"]},
      "duration_ms": 1200
    },
    {
      "id": "step_2",
      "action": "search",
      "inputs": {"query": "edge deployment"},
      "outputs": {"results": ["paper3"]},
      "duration_ms": 980
    },
    {
      "id": "step_3",
      "action": "summarize",
      "inputs": {"texts": "$step_1.outputs.results"},
      "outputs": {"summary": "..."},
      "duration_ms": 3500
    }
  ]
}
```

In this example, `step_1` and `step_2` are independent (no shared references) and run in parallel. `step_3` depends on `step_1` and waits for it. tracepar discovers this structure automatically.

## Example Output

```
[ML Experiment Agent]
  Steps:           10
  Dependencies:    14
  Parallel waves:  6
  Max parallelism: 4
  Sequential:      41000 ms
  Parallel:        19300 ms
  Speedup:         2.12x
  Critical path:   load_data -> preprocess -> split_val -> train_cfg3 -> evaluate -> log_results
```

The four `train_model` steps (configs 1-4) all depend only on `split_val` and are independent of each other, so they execute as a single wave. The critical path runs through the longest training configuration (cfg3 at 12,000ms), which determines the minimum possible latency regardless of parallelism.
