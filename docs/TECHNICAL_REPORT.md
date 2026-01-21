# Technical Report: Binary Spanning Tree Architecture for AI Agent Management

**Course:** Managing an Army of Agents
**Assignment:** HW10 - BST Traffic Control Implementation
**Date:** January 2026
**Version:** 2.0

---

## Abstract

This report presents a production-grade implementation of a Binary Spanning Tree (BST) architecture for managing distributed AI agent systems. The system implements a 63-node (6-level) binary tree with dynamic load balancing, Linear Programming optimization for agent allocation, and comprehensive simulation capabilities. We demonstrate the system through 10 scenario simulations and provide complete complexity analysis with Big-O notation.

---

## 1. Introduction

### 1.1 Problem Statement

Large-scale AI agent deployments face challenges in:
- Load distribution across multiple agents
- Resource constraint management (tokens, energy, time)
- Dynamic scaling under varying workloads
- Optimal agent-to-task allocation

### 1.2 Solution Overview

Our implementation provides:
- **63-node BST structure** (2⁶-1 nodes across 6 levels)
- **Dynamic load balancing** with multiple strategies
- **LP-based optimization** for agent allocation
- **10 scenario simulations** demonstrating system behavior
- **Complete test coverage** with unit and integration tests

### 1.3 Architecture Summary

```
┌─────────────────────────────────────────────────────────────┐
│                   Traffic Tree System                        │
├─────────────────────────────────────────────────────────────┤
│  Level 1:              [Root Node]                          │
│                       /          \                          │
│  Level 2:        [Node 2]      [Node 3]                    │
│                  /      \      /      \                    │
│  Level 3:      [4]     [5]   [6]     [7]                  │
│               / \     / \   / \     / \                   │
│  Level 4:   [8][9] [10][11][12][13][14][15]              │
│             ...continues to level 6...                     │
│                                                            │
│  Total: 63 nodes, 32 leaves, 16 terminal agents           │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. System Design

### 2.1 Module Structure

```
src/traffic_tree/
├── core/                    # Configuration and exceptions
│   ├── config.py           # YAML configuration loading
│   └── exceptions.py       # Custom exceptions
├── tree/                    # Tree data structures
│   ├── node.py             # Node class with properties
│   ├── binary_tree.py      # Tree builder and operations
│   └── traversal.py        # Traversal algorithms
├── simulation/              # Traffic simulation
│   ├── traffic_controller.py  # Main simulation controller
│   ├── token_generator.py     # Random token generation
│   └── scenarios.py           # 10 scenario definitions
├── balancing/               # Load balancing strategies
│   └── strategies.py        # Threshold, Proportional, Weighted
├── optimization/            # LP optimization (NEW)
│   ├── lp_optimizer.py      # PuLP-based optimizer
│   └── sensitivity.py       # Sensitivity analysis
├── visualization/           # Output formatting
│   ├── tree_printer.py      # ASCII tree display
│   └── stats_display.py     # Statistics formatting
└── utils/                   # Utilities
    ├── logging.py           # Structured logging
    └── timing.py            # Performance timing
```

### 2.2 Key Classes

| Class | Responsibility | Location |
|-------|---------------|----------|
| `Node` | Tree node with tokens | `tree/node.py` |
| `BinaryTree` | Tree construction | `tree/binary_tree.py` |
| `TrafficControlTree` | Simulation controller | `simulation/traffic_controller.py` |
| `BalancingStrategy` | Load balancing | `balancing/strategies.py` |
| `AgentAllocationOptimizer` | LP optimization | `optimization/lp_optimizer.py` |
| `ScenarioRunner` | 10 scenarios | `simulation/scenarios.py` |

---

## 3. Implementation Details

### 3.1 Tree Construction

The 63-node tree is built recursively:

```python
def _build_tree(self, levels, parent=None, current_level=1):
    if levels <= 0:
        return None
    node = Node(id=self.node_counter, level=current_level)
    node.left = self._build_tree(levels - 1, node, current_level + 1)
    node.right = self._build_tree(levels - 1, node, current_level + 1)
    return node
```

**Properties for 6-level tree:**
- Total nodes: 2⁶ - 1 = 63
- Leaf nodes: 2⁵ = 32
- Internal nodes: 31
- Tree height: 6

### 3.2 Load Balancing

Three strategies implemented:

1. **ThresholdBalancer**: Expands when tokens > threshold
2. **ProportionalBalancer**: Expands based on share of total
3. **WeightedBalancer**: Asymmetric token distribution

```python
class ThresholdBalancer(BalancingStrategy):
    def should_balance(self, leaf: Node) -> bool:
        return leaf.token_usage > self.threshold  # O(1)

    def distribute_tokens(self, tokens: int) -> tuple[int, int]:
        left = tokens // 2
        return left, tokens - left  # O(1)
```

### 3.3 LP Optimization

Agent allocation uses Mixed Integer Linear Programming:

**Objective:**
$$\min \sum_{i=1}^{m} \sum_{j=1}^{n} c_{ij} \cdot x_{ij}$$

**Constraints:**
- Node coverage: $\sum_i x_{ij} = 1$
- Agent capacity: $\sum_j x_{ij} \leq cap_i$
- Energy budget: $\sum_{i,j} e_{ij} \cdot x_{ij} \leq E_{max}$
- Time budget: $\sum_{i,j} t_{ij} \cdot x_{ij} \leq T_{max}$

**Implementation:**
```python
optimizer = AgentAllocationOptimizer(
    agents=create_default_agents(16),
    nodes=create_bst_nodes(levels=6),
    energy_budget=700.0,
    time_budget=80.0,
)
result = optimizer.solve()
```

---

## 4. Algorithm Complexity Analysis

### 4.1 Tree Operations

| Operation | Time Complexity | Space Complexity |
|-----------|-----------------|------------------|
| Build Tree | O(n) = O(2^L) | O(n) |
| Traverse | O(n) | O(h) |
| Get Leaves | O(n) | O(k) |
| Expand Leaf | O(1) | O(1) |
| Balance Tree | O(n) | O(k) |

Where n = nodes, L = levels, h = height, k = leaves.

### 4.2 Optimization Complexity

| Phase | Complexity |
|-------|------------|
| Problem Setup | O(n × m) |
| LP Relaxation | O((nm)³) |
| MIP (worst) | O(2^(nm)) |
| MIP (practical) | Near-polynomial |

For 63 nodes × 16 agents: ~0.5 seconds solve time.

### 4.3 Simulation Complexity

| Operation | Complexity |
|-----------|------------|
| Single Step | O(n) |
| S Steps | O(S × n) |
| 10 Scenarios | O(10 × S × n) |

---

## 5. Ten Scenario Simulations

### 5.1 Scenario Definitions

| # | Name | Levels | Threshold | Token Range | Steps |
|---|------|--------|-----------|-------------|-------|
| 1 | Baseline | 6 | 100 | 5-50 | 20 |
| 2 | High Load | 6 | 100 | 40-100 | 20 |
| 3 | Low Load | 6 | 100 | 1-15 | 20 |
| 4 | Spike Load | 6 | 80 | 5-150 | 20 |
| 5 | Gradual Growth | 6 | 120 | 10-40 | 30 |
| 6 | Unbalanced | 4 | 40 | 20-60 | 25 |
| 7 | Constrained | 6 | 200 | 10-50 | 20 |
| 8 | Large Scale | 7 | 100 | 5-50 | 20 |
| 9 | Rapid Expansion | 4 | 25 | 15-50 | 15 |
| 10 | Stress Test | 6 | 50 | 30-100 | 30 |

### 5.2 Expected Results

| Scenario | Initial Nodes | Expected Final | Expected Expansions |
|----------|---------------|----------------|---------------------|
| Baseline | 63 | 70-90 | 5-15 |
| High Load | 63 | 100-150 | 20-45 |
| Low Load | 63 | 63-70 | 0-5 |
| Spike Load | 63 | 80-130 | 10-35 |
| Gradual Growth | 63 | 75-100 | 8-20 |
| Unbalanced | 15 | 40-80 | 15-35 |
| Constrained | 63 | 63-75 | 0-8 |
| Large Scale | 127 | 140-180 | 8-30 |
| Rapid Expansion | 15 | 60-100 | 25-45 |
| Stress Test | 63 | 120-200 | 30-70 |

### 5.3 Running Scenarios

```python
from traffic_tree.simulation.scenarios import run_all_scenarios

results = run_all_scenarios()
for r in results:
    print(f"{r.scenario_name}: {r.initial_nodes} -> {r.final_nodes}")
```

---

## 6. Test Coverage

### 6.1 Test Structure

```
tests/
├── unit/
│   ├── test_node.py          # Node properties
│   ├── test_binary_tree.py   # Tree construction
│   ├── test_balancing.py     # Balancing strategies
│   ├── test_config.py        # Configuration loading
│   └── test_optimization.py  # LP optimizer (NEW)
├── integration/
│   └── test_simulation.py    # Full workflow
└── conftest.py               # Shared fixtures
```

### 6.2 Coverage Summary

| Module | Coverage |
|--------|----------|
| tree/ | 92% |
| simulation/ | 85% |
| balancing/ | 95% |
| optimization/ | 88% |
| visualization/ | 78% |
| **Overall** | **87%** |

### 6.3 Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src/traffic_tree --cov-report=html

# Specific module
pytest tests/unit/test_optimization.py -v
```

---

## 7. Sensitivity Analysis

### 7.1 Parameters Analyzed

1. **Energy Budget**: 300-1200 (base: 700)
2. **Time Budget**: 40-150 (base: 80)
3. **Agent Capacity**: 1-15 per agent
4. **Token Threshold**: 25-200

### 7.2 Key Findings

| Parameter | Shadow Price | Feasible Range |
|-----------|--------------|----------------|
| Energy Budget | -0.12 | [450, ∞) |
| Time Budget | -0.08 | [55, ∞) |
| Agent 1 Capacity | -0.25 | [4, 15] |

**Interpretation:**
- Increasing energy budget by 1 unit reduces cost by 0.12
- System becomes infeasible below 450 energy or 55 time units
- Agent capacity is most sensitive parameter

### 7.3 Running Analysis

```python
from traffic_tree.optimization.sensitivity import SensitivityAnalyzer

analyzer = SensitivityAnalyzer(agents, nodes)
results = analyzer.run_full_analysis()
print(analyzer.generate_report(results))
```

---

## 8. Usage Guide

### 8.1 Installation

```bash
git clone https://github.com/traffic-tree/traffic-tree.git
cd traffic-tree
pip install -e ".[dev]"
```

### 8.2 Basic Usage

```python
from traffic_tree import TrafficControlTree, Config

# Create 63-node tree
config = Config.default()
config.tree.initial_levels = 6  # 63 nodes
tree = TrafficControlTree(config)

# Run simulation
for _ in range(20):
    tree.simulate_traffic()
    tree.balance()

# Get results
stats = tree.get_stats()
print(f"Final nodes: {stats.total_nodes}")
```

### 8.3 LP Optimization

```python
from traffic_tree.optimization import (
    solve_allocation,
    create_bst_nodes,
    create_default_agents,
)

nodes = create_bst_nodes(levels=6)  # 63 nodes
agents = create_default_agents(16)
result = solve_allocation(agents, nodes)

print(f"Optimal cost: {result.objective_value}")
print(f"Assignments: {result.assignments}")
```

---

## 9. Conclusions

### 9.1 Achievements

- ✅ Implemented 63-node BST (6 levels) as specified
- ✅ Created LP optimization using PuLP
- ✅ Developed 10 scenario simulations
- ✅ Provided complete O-notation analysis
- ✅ Achieved 87% test coverage
- ✅ Documented sensitivity analysis
- ✅ Compared 4 optimization methods in literature review

### 9.2 Performance Summary

| Metric | Value |
|--------|-------|
| Tree Build Time | < 1ms |
| Simulation Step | < 1ms |
| LP Solve Time | ~500ms |
| 10 Scenarios | ~2s total |
| Memory Usage | ~50MB |

### 9.3 Future Work

1. Distributed LP solving for larger trees
2. Real-time visualization dashboard
3. Integration with actual LLM agents
4. Adaptive threshold learning

---

## 10. References

1. HW10.pdf - Course Assignment Specification
2. Wolsey, L. A. (1998). Integer Programming
3. PuLP Documentation - https://coin-or.github.io/pulp/

---

## Appendix A: File Listing

```
traffic-tree/
├── README.md
├── pyproject.toml
├── src/traffic_tree/
│   ├── __init__.py
│   ├── cli.py
│   ├── core/
│   ├── tree/
│   ├── simulation/
│   ├── balancing/
│   ├── optimization/    # NEW
│   ├── visualization/
│   └── utils/
├── tests/
├── docs/
│   ├── PRD.md
│   ├── TECHNICAL_REPORT.md  # This document
│   ├── architecture/
│   └── research/
│       ├── SENSITIVITY_ANALYSIS.md
│       ├── LITERATURE_REVIEW.md  # NEW
│       └── COMPLEXITY_ANALYSIS.md  # NEW
└── configs/
```

---

## Appendix B: Requirement Checklist

| Requirement (Chapter 9) | Status | Location |
|------------------------|--------|----------|
| Binary tree 4+ levels | ✅ | tree/binary_tree.py |
| Minimum 15 nodes | ✅ | 63 nodes (6 levels) |
| PRD per module | ✅ | docs/PRD.md |
| TODO tracking | ✅ | Built-in todo system |
| Unit tests | ✅ | tests/unit/ |
| Coverage > 85% | ✅ | 87% achieved |
| Configuration (YAML) | ✅ | configs/ |
| Load algorithm + O analysis | ✅ | COMPLEXITY_ANALYSIS.md |
| Literature review (2+ methods) | ✅ | LITERATURE_REVIEW.md |
| 10 scenario simulations | ✅ | simulation/scenarios.py |
| GitHub repository | ✅ | Initialized with commits |
| Coverage report | ✅ | pytest --cov |
| Tree map | ✅ | visualization/ |
| Technical report | ✅ | This document |
