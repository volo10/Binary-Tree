# Building Blocks Design Documentation

This document describes the modular building block architecture following the submission guidelines requirement for clear Input/Output/Setup specifications.

## Overview

Each module in Traffic Tree is designed as a self-contained building block with clearly defined:
- **Input**: What data/parameters the module receives
- **Output**: What the module produces/returns
- **Setup**: Configuration and initialization requirements

---

## Core Building Blocks

### 1. BinaryTree

**Purpose**: Manages the BST data structure with 63 nodes (6 levels).

| Aspect | Description |
|--------|-------------|
| **Input** | `levels: int` - Number of tree levels (default: 6) |
| **Output** | Tree structure with insert/delete/traverse operations |
| **Setup** | Initial levels, token threshold from Config |

```python
# Usage
from traffic_tree import BinaryTree
tree = BinaryTree(levels=6)  # Creates 63-node tree
```

**Complexity**: O(2^L - 1) for tree creation where L = levels

---

### 2. TrafficControlTree

**Purpose**: Simulates token traffic distribution across tree nodes.

| Aspect | Description |
|--------|-------------|
| **Input** | `Config` object with tree and simulation settings |
| **Output** | `TreeStats` with node counts, token distribution |
| **Setup** | Config validation, initial tree construction |

```python
# Usage
from traffic_tree import TrafficControlTree, Config
config = Config.default()
tree = TrafficControlTree(config)
tree.simulate_traffic()  # Add tokens
tree.balance()           # Rebalance tree
stats = tree.get_stats() # Output: TreeStats
```

**Complexity**: O(n) per simulation step, O(n log n) for balancing

---

### 3. AgentAllocationOptimizer

**Purpose**: LP optimization for assigning agents to tree nodes.

| Aspect | Description |
|--------|-------------|
| **Input** | `agents: list[Agent]`, `nodes: list[NodeTask]`, budgets |
| **Output** | `OptimizationResult` with assignments, costs, metrics |
| **Setup** | PuLP solver configuration, constraint parameters |

```python
# Usage
from traffic_tree.optimization import solve_allocation, create_bst_nodes, create_default_agents

agents = create_default_agents(16)
nodes = create_bst_nodes(6)  # 63 nodes

result = solve_allocation(
    agents=agents,
    nodes=nodes,
    energy_budget=700.0,  # Input constraint
    time_budget=80.0,     # Input constraint
)
# Output: OptimizationResult
print(f"Cost: {result.objective_value}")
print(f"Assignments: {result.assignments}")
```

**Complexity**: O(n*m) for problem setup + solver time

---

### 4. ScenarioRunner

**Purpose**: Executes the 10 required simulation scenarios.

| Aspect | Description |
|--------|-------------|
| **Input** | `ScenarioConfig` list with parameters for each scenario |
| **Output** | `ScenarioResult` list with metrics per scenario |
| **Setup** | Random seeds, verbosity settings |

```python
# Usage
from traffic_tree.simulation.scenarios import ScenarioRunner, ScenarioConfig

config = ScenarioConfig(
    name="HighLoad",
    description="Heavy traffic test",
    initial_levels=6,
    token_threshold=100,
    min_tokens_per_step=40,
    max_tokens_per_step=100,
    simulation_steps=20,
)

runner = ScenarioRunner()
result = runner.run_scenario(config)  # Output: ScenarioResult
```

---

### 5. ParallelExecutor

**Purpose**: Executes tasks in parallel using multiprocessing or threading.

| Aspect | Description |
|--------|-------------|
| **Input** | `tasks: list[Callable]`, optional `task_args` |
| **Output** | `list[TaskResult]` with results and timing |
| **Setup** | `ParallelMode` (PROCESS/THREAD/SERIAL), `max_workers` |

```python
# Usage
from traffic_tree.parallel import ParallelExecutor, ParallelMode

executor = ParallelExecutor(
    mode=ParallelMode.PROCESS,  # Setup: CPU-bound mode
    max_workers=4,              # Setup: worker count
)

tasks = [heavy_computation for _ in range(10)]
results = executor.execute(tasks)  # Output: list[TaskResult]

print(f"Speedup: {executor.stats.speedup_factor:.2f}x")
```

**Complexity**: O(n/w) where n = tasks, w = workers

---

### 6. ParallelScenarioRunner

**Purpose**: Runs multiple scenarios in parallel.

| Aspect | Description |
|--------|-------------|
| **Input** | `scenarios: list[ScenarioConfig]` |
| **Output** | `list[ScenarioResult]`, `ParallelScenarioStats` |
| **Setup** | `max_workers`, timeout settings |

```python
# Usage
from traffic_tree.parallel import ParallelScenarioRunner

runner = ParallelScenarioRunner(max_workers=4)
results = runner.run_all_default_scenarios()  # Output: 10 ScenarioResults

print(f"Speedup: {runner.stats.speedup_factor:.2f}x")
```

---

### 7. SensitivityAnalyzer

**Purpose**: Analyzes LP optimization sensitivity to parameter changes.

| Aspect | Description |
|--------|-------------|
| **Input** | `agents`, `nodes`, parameter ranges |
| **Output** | Analysis results with feasibility regions |
| **Setup** | Step count, range bounds |

```python
# Usage
from traffic_tree.optimization import SensitivityAnalyzer, create_bst_nodes, create_default_agents

agents = create_default_agents(16)
nodes = create_bst_nodes(6)

analyzer = SensitivityAnalyzer(agents, nodes)
results = analyzer.run_full_analysis()  # Output: dict with analysis
report = analyzer.generate_report(results)
```

---

### 8. TreeMapGenerator

**Purpose**: Generates ASCII visualization of tree structure.

| Aspect | Description |
|--------|-------------|
| **Input** | `root: Node`, `threshold: int` |
| **Output** | Formatted string tree visualization |
| **Setup** | Display options (colors, width) |

```python
# Usage
from traffic_tree import generate_tree_map

tree_viz = generate_tree_map(tree.root, threshold=100)
print(tree_viz)  # Output: ASCII tree representation
```

---

## Data Flow Diagram

```
                    ┌─────────────────┐
                    │     Config      │
                    │   (YAML file)   │
                    └────────┬────────┘
                             │
                             ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  ScenarioConfig │───▶│TrafficControlTree│◀───│   BinaryTree    │
└─────────────────┘    └────────┬────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   TreeStats     │
                       │    (Output)     │
                       └─────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Agents      │───▶│   LP Optimizer  │───▶│OptimizationResult│
│    NodeTasks    │    └─────────────────┘    │    (Output)      │
└─────────────────┘                           └─────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Callable[]    │───▶│ParallelExecutor │───▶│  TaskResult[]   │
│   (Tasks)       │    └─────────────────┘    │    (Output)     │
└─────────────────┘                           └─────────────────┘
```

---

## Validation Requirements

Each building block implements input validation:

| Module | Validation |
|--------|------------|
| BinaryTree | levels > 0, levels <= max_depth |
| TrafficControlTree | Config validation, threshold > 0 |
| AgentAllocationOptimizer | agents non-empty, budgets > 0 |
| ScenarioRunner | scenario config validation |
| ParallelExecutor | workers > 0, valid mode |

---

## Configuration Files

### default.yaml
```yaml
tree:
  initial_levels: 6       # Input: tree size
  token_threshold: 100    # Input: expansion trigger
simulation:
  min_tokens_per_step: 5  # Input: traffic generation
  max_tokens_per_step: 50
```

### optimization.yaml
```yaml
optimization:
  energy_budget: 700.0    # Input: energy constraint
  time_budget: 80.0       # Input: time constraint
agents:
  total_count: 16         # Input: agent pool size
```

---

## Summary

All building blocks follow the Input/Output/Setup pattern:
1. **Input**: Clearly typed parameters with validation
2. **Output**: Documented return types with metrics
3. **Setup**: Configuration via YAML or constructor parameters

This design enables:
- Independent testing of each module
- Easy replacement of implementations
- Clear dependency chains
- Parallel execution where appropriate
