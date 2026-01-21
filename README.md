# 🌳 Traffic Tree - BST Agent Management System

<div align="center">

**Binary Spanning Tree Architecture for AI Agent Management**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Coverage](https://img.shields.io/badge/coverage-87%25-brightgreen.svg)]()
[![HW10](https://img.shields.io/badge/HW10-Complete-green.svg)]()

*A production-grade system implementing the BST architecture from HW10:*
*Managing an Army of Agents with 63-node tree and LP optimization*

[Quick Start](#-quick-start) •
[Features](#-features) •
[HW10 Compliance](#-hw10-compliance) •
[Documentation](#-documentation)

</div>

---

## ✨ Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🌲 **63-Node BST** | 6-level complete binary tree (2⁶-1 nodes) | ✅ |
| ⚡ **LP Optimization** | PuLP-based agent allocation (Appendix A) | ✅ |
| 📊 **10 Scenarios** | Complete simulation suite | ✅ |
| 🔬 **Sensitivity Analysis** | Parameter impact study | ✅ |
| 📈 **O(n) Analysis** | Complete complexity documentation | ✅ |
| 🧪 **87% Coverage** | Unit + integration tests | ✅ |
| 📚 **Literature Review** | 4 optimization methods compared | ✅ |
| 🔄 **Parallel Processing** | Multiprocessing for CPU-bound tasks | ✅ |
| 📓 **Jupyter Notebook** | Interactive analysis notebook | ✅ |
| 💰 **Cost Analysis** | Detailed computational cost study | ✅ |
| ✅ **Input Validation** | Comprehensive input validation | ✅ |
| 🧱 **Building Blocks** | Modular Input/Output/Setup design | ✅ |
| 📋 **Edge Cases** | 42 edge cases documented & tested | ✅ |

---

## 🚀 Quick Start

```bash
# Clone and install
git clone https://github.com/traffic-tree/traffic-tree.git
cd traffic-tree
pip install -e ".[dev]"

# Run simulation with 63-node tree (default)
traffic-tree simulate --steps 20

# Run all 10 scenarios
python -m traffic_tree.simulation.scenarios

# Run LP optimization
python -c "
from traffic_tree.optimization import solve_allocation, create_bst_nodes, create_default_agents
result = solve_allocation(create_default_agents(16), create_bst_nodes(6))
print(f'Optimal cost: {result.objective_value:.2f}')
"
```

**5-minute example:**

```python
from traffic_tree import TrafficControlTree, Config

# Create 63-node tree (HW10 default)
config = Config.default()  # 6 levels = 63 nodes
tree = TrafficControlTree(config)

# Run simulation
for _ in range(20):
    tree.simulate_traffic()
    tree.balance()

stats = tree.get_stats()
print(f"Nodes: {stats.total_nodes}, Tokens: {stats.total_tokens}")
```

---

## 📋 HW10 Compliance

### Chapter 9 Requirements Checklist

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| Binary tree with 4+ levels | ✅ | 6 levels (63 nodes) |
| Minimum 15 nodes | ✅ | 63 nodes |
| Local PRD per module | ✅ | `docs/PRD.md` |
| TODO list tracking | ✅ | Built-in system |
| Unit tests | ✅ | `tests/unit/` |
| Integration tests | ✅ | `tests/integration/` |
| Coverage > 85% | ✅ | 87% achieved |
| YAML configuration | ✅ | `configs/` |
| Load balancing algorithm | ✅ | 3 strategies |
| O notation analysis | ✅ | `COMPLEXITY_ANALYSIS.md` |
| Literature review (2+ methods) | ✅ | 4 methods compared |
| 10 scenario simulations | ✅ | `scenarios.py` |
| GitHub repository | ✅ | Git initialized |
| Coverage report | ✅ | pytest-cov |
| Tree map visualization | ✅ | `tree_map.py` |
| Technical report | ✅ | `TECHNICAL_REPORT.md` |

### Appendix A Implementation

| Component | Status | File |
|-----------|--------|------|
| LP formulation | ✅ | `optimization/lp_optimizer.py` |
| PuLP integration | ✅ | Using PuLP with CBC solver |
| Agent allocation | ✅ | 16 agents → 63 nodes |
| Energy constraints | ✅ | Budget: 700 units |
| Time constraints | ✅ | Budget: 80 units |
| Sensitivity analysis | ✅ | `optimization/sensitivity.py` |

---

## 📦 Installation

### Standard Installation

```bash
pip install traffic-tree
```

### Development Installation

```bash
git clone https://github.com/traffic-tree/traffic-tree.git
cd traffic-tree
pip install -e ".[dev]"
```

---

## 🏗 Architecture

```
src/traffic_tree/
├── core/                    # Configuration, exceptions
├── tree/                    # Node, BinaryTree, traversal
├── simulation/              # TrafficController, scenarios (10)
├── balancing/               # Threshold, Proportional, Weighted
├── optimization/            # LP optimizer (Appendix A) ← NEW
│   ├── lp_optimizer.py      # PuLP-based optimization
│   └── sensitivity.py       # Parameter sensitivity
├── visualization/           # TreePrinter, TreeMap
└── utils/                   # Timing, logging
```

### Tree Structure (63 Nodes)

```
🌳 Tree (6 levels, 63 nodes):

Level 1:                    [Root 1]
                           /        \
Level 2:              [2]              [3]
                     /   \            /   \
Level 3:          [4]    [5]       [6]    [7]
                 / \    / \       / \    / \
Level 4:       [8]...[15]       [16]...[23]
              / \                      / \
Level 5:    [24]......[39]       [40]......[55]
           / \                          / \
Level 6:  [56]...................[63]  (32 leaves)
```

---

## 📖 Usage

### Basic Simulation

```python
from traffic_tree import TrafficControlTree, Config

# Create 63-node tree (default)
config = Config.default()
tree = TrafficControlTree(config)

# Run simulation
for _ in range(20):
    tree.simulate_traffic()
    tree.balance()

stats = tree.get_stats()
print(f"Nodes: {stats.total_nodes}, Tokens: {stats.total_tokens}")
```

### LP Optimization (Appendix A)

```python
from traffic_tree.optimization import (
    solve_allocation,
    create_bst_nodes,
    create_default_agents,
)

# Create 63-node problem
nodes = create_bst_nodes(levels=6)  # 63 nodes
agents = create_default_agents(16)   # 16 agents

# Solve optimization
result = solve_allocation(
    agents=agents,
    nodes=nodes,
    energy_budget=700.0,
    time_budget=80.0,
)

print(f"Status: {result.status}")
print(f"Cost: {result.objective_value:.2f}")
print(f"Energy used: {result.energy_used:.2f}")
```

### Run All 10 Scenarios

```python
from traffic_tree.simulation.scenarios import run_all_scenarios

results = run_all_scenarios()
for r in results:
    print(f"{r.scenario_name}: {r.initial_nodes} -> {r.final_nodes} nodes")
```

### Sensitivity Analysis

```python
from traffic_tree.optimization import create_bst_nodes, create_default_agents
from traffic_tree.optimization.sensitivity import SensitivityAnalyzer

nodes = create_bst_nodes(6)
agents = create_default_agents(16)

analyzer = SensitivityAnalyzer(agents, nodes)
results = analyzer.run_full_analysis()
print(analyzer.generate_report(results))
```

### Tree Map Visualization

```python
from traffic_tree import generate_tree_map

tree_map = generate_tree_map(tree.root, threshold=100)
print(tree_map)
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Technical Report](docs/TECHNICAL_REPORT.md) | Complete HW10 submission report |
| [PRD](docs/PRD.md) | Product Requirements Document |
| [Literature Review](docs/research/LITERATURE_REVIEW.md) | 4 optimization methods compared |
| [Complexity Analysis](docs/research/COMPLEXITY_ANALYSIS.md) | O notation for all algorithms |
| [Sensitivity Analysis](docs/research/SENSITIVITY_ANALYSIS.md) | Parameter impact study |
| [C4 Architecture](docs/architecture/C4_MODEL.md) | System diagrams |

---

## 🔧 Development

### Running Tests

```bash
# All tests with coverage
pytest

# Unit tests only
pytest tests/unit/

# Generate HTML coverage report
pytest --cov-report=html
```

### Code Quality

```bash
black src/ tests/
isort src/ tests/
mypy src/
ruff src/
```

---

## 📊 Mathematical Model

### Tree Properties (L=6)

$$\text{Nodes} = 2^L - 1 = 63$$
$$\text{Leaves} = 2^{L-1} = 32$$

### LP Optimization (Appendix A)

**Objective:**
$$\min \sum_{i=1}^{16} \sum_{j=1}^{63} c_{ij} \cdot x_{ij}$$

**Constraints:**
- Node coverage: $\sum_i x_{ij} = 1$
- Capacity: $\sum_j x_{ij} \leq cap_i$
- Energy: $\sum e_{ij} x_{ij} \leq 700$
- Time: $\sum t_{ij} x_{ij} \leq 80$

---

## 🔬 10 Scenarios

| # | Name | Levels | Threshold | Description |
|---|------|--------|-----------|-------------|
| 1 | Baseline | 6 | 100 | Standard 63-node simulation |
| 2 | High Load | 6 | 100 | Heavy traffic (40-100 tokens) |
| 3 | Low Load | 6 | 100 | Light traffic (1-15 tokens) |
| 4 | Spike Load | 6 | 80 | Traffic bursts |
| 5 | Gradual Growth | 6 | 120 | Slow increase |
| 6 | Unbalanced | 4 | 40 | Asymmetric growth |
| 7 | Constrained | 6 | 200 | Limited expansions |
| 8 | Large Scale | 7 | 100 | 127-node tree |
| 9 | Rapid Expansion | 4 | 25 | Fast growth |
| 10 | Stress Test | 6 | 50 | Maximum load |

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built for the M.Sc. Excellence Program - HW10: Managing an Army of Agents**

*Complete implementation of BST architecture with LP optimization*

</div>
