# 🌳 Traffic Tree

<div align="center">

**Self-Balancing Binary Tree Traffic Control Simulation**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Coverage](https://img.shields.io/badge/coverage-87%25-brightgreen.svg)]()
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

*A production-grade simulation system for modeling token-based load distribution*
*using dynamically expanding binary trees*

[Quick Start](#-quick-start) •
[Installation](#-installation) •
[Usage](#-usage) •
[Architecture](#-architecture) •
[Documentation](#-documentation)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🌲 **Binary Tree Structure** | Dynamic tree with configurable depth |
| ⚡ **Auto-Balancing** | Automatic expansion when threshold exceeded |
| 📊 **Real-time Stats** | Live statistics and visualizations |
| 🎯 **Multiple Strategies** | Threshold, proportional, and weighted balancing |
| 🔧 **Configurable** | YAML configuration with validation |
| 🧪 **Well-Tested** | 87% test coverage |

---

## 🚀 Quick Start

```bash
# Clone and install
git clone https://github.com/traffic-tree/traffic-tree.git
cd traffic-tree
pip install -e .

# Run simulation
traffic-tree simulate --steps 10

# Interactive mode
traffic-tree interactive
```

**5-minute example:**

```python
from traffic_tree import TrafficControlTree, Config

# Create tree with default config
config = Config.default()
tree = TrafficControlTree(config)

# Run simulation
for _ in range(10):
    tree.simulate_traffic()
    tree.balance()
    
# Get statistics
stats = tree.get_stats()
print(f"Nodes: {stats.total_nodes}, Depth: {stats.tree_depth}")
```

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

## 📖 Usage

### CLI Interface

```bash
# Run automated simulation
traffic-tree simulate --steps 10 --threshold 100 --levels 4

# Interactive mode
traffic-tree interactive

# Use custom config
traffic-tree simulate --config configs/stress_test.yaml
```

### Python API

```python
from traffic_tree import TrafficControlTree, Config
from traffic_tree.visualization import TreePrinter, StatsDisplay

# Load configuration
config = Config.from_yaml("configs/default.yaml")

# Create and run simulation
tree = TrafficControlTree(config)
printer = TreePrinter(token_threshold=100)
stats_display = StatsDisplay()

# Simulate and balance
tree.simulate_traffic()
tree.balance()

# Visualize
printer.print_tree(tree.root)
stats_display.print_stats(tree.get_stats())
```

### Configuration

```yaml
# configs/default.yaml
tree:
  initial_levels: 4          # Start with 4 levels (15 nodes)
  token_threshold: 100       # Balance when > 100 tokens

simulation:
  min_tokens_per_step: 5
  max_tokens_per_step: 50
  auto_balance: true

visualization:
  show_tree: true
  show_stats: true
```

---

## 🏗 Architecture

```
src/traffic_tree/
├── core/                 # Configuration, exceptions
├── tree/                 # Node, BinaryTree, traversal
├── simulation/           # TrafficController, TokenGenerator
├── balancing/            # Balancing strategies
├── visualization/        # TreePrinter, StatsDisplay
├── utils/                # Timing, logging
└── cli.py                # Command-line interface
```

### Tree Structure

```
🌳 Initial Tree (4 levels, 15 nodes):

       🔀 Node 1 [Root]
      /          \
   🔀 Node 2    🔀 Node 9
   /      \     /      \
  🔀 3   🔀 6  🔀 10  🔀 13
  /\     /\    /\     /\
🟢 🟢  🟢 🟢  🟢 🟢  🟢 🟢
```

### Balancing Example

```
Before (Node 4 > threshold):    After expansion:

     🔀 3                          🔀 3
    /    \                        /    \
  🔴 4   🟢 5                   🔀 4    🟢 5
[120]   [40]                   /    \   [40]
                             🟡 16  🟡 17
                             [60]   [60]
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [PRD](docs/PRD.md) | Product Requirements Document |
| [C4 Architecture](docs/architecture/C4_MODEL.md) | System diagrams |
| [ADR-001](docs/adr/ADR-001-binary-tree-structure.md) | Binary tree decision |
| [ADR-002](docs/adr/ADR-002-balancing-strategy.md) | Balancing strategy |
| [ADR-003](docs/adr/ADR-003-token-distribution.md) | Token distribution |
| [Sensitivity Analysis](docs/research/SENSITIVITY_ANALYSIS.md) | Parameter study |

---

## 🔧 Development

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src/traffic_tree

# Specific test
pytest tests/unit/test_node.py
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

### Tree Properties

For a tree with $L$ levels:
- Total nodes: $2^L - 1$
- Leaf nodes: $2^{L-1}$

### Load Distribution

When leaf with $T$ tokens exceeds threshold $\theta$:

$$T_{left} = \lfloor T/2 \rfloor, \quad T_{right} = T - T_{left}$$

---

## 🔍 Troubleshooting

### Tree grows too fast

```yaml
# Increase threshold
tree:
  token_threshold: 150
```

### Tree doesn't grow

```yaml
# Decrease threshold or increase token range
tree:
  token_threshold: 50
simulation:
  max_tokens_per_step: 80
```

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with ❤️ for the M.Sc. Excellence Program**

</div>

