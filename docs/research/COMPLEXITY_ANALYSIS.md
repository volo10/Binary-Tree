# Algorithm Complexity Analysis (Big-O Notation)

## 1. Overview

This document provides formal complexity analysis for all algorithms implemented in the Traffic Tree BST system, as required by HW10 Chapter 9.

---

## 2. Notation Reference

| Symbol | Meaning |
|--------|---------|
| n | Number of nodes in tree |
| m | Number of agents |
| L | Number of tree levels |
| k | Number of leaves |
| h | Tree height |

Key relationship: For a complete binary tree with L levels:
- $n = 2^L - 1$
- $k = 2^{L-1}$ (leaves)
- $h = L$

For L=6: n=63, k=32, h=6

---

## 3. Tree Operations

### 3.1 Tree Construction

**Function:** `BinaryTree.build(levels)`

```python
def _build_tree(self, levels, parent, current_level):
    if levels <= 0:
        return None
    node = Node(id=self.node_counter, level=current_level)
    node.left = self._build_tree(levels - 1, node, current_level + 1)
    node.right = self._build_tree(levels - 1, node, current_level + 1)
    return node
```

**Analysis:**
- Visits each node exactly once
- Each visit does O(1) work

**Complexity:** $O(n) = O(2^L - 1)$

**Space:** $O(L)$ for recursion stack + $O(n)$ for tree storage

---

### 3.2 Get All Nodes (Traversal)

**Function:** `get_all_nodes()`

```python
def get_all_nodes(self, node=None):
    if node is None:
        node = self.root
    nodes = [node]
    if node.left:
        nodes.extend(self.get_all_nodes(node.left))
    if node.right:
        nodes.extend(self.get_all_nodes(node.right))
    return nodes
```

**Analysis:**
- Pre-order traversal visiting each node once
- List operations: extend() is O(k) where k = subtree size

**Time Complexity:** $O(n)$

**Space Complexity:** $O(n)$ for result list + $O(L)$ for stack

---

### 3.3 Get Leaves

**Function:** `get_leaves()`

```python
def get_all_leaves(self, node=None):
    if node.is_leaf:
        return [node]
    leaves = []
    if node.left:
        leaves.extend(self.get_all_leaves(node.left))
    if node.right:
        leaves.extend(self.get_all_leaves(node.right))
    return leaves
```

**Analysis:**
- Traverses all nodes to find leaves
- Returns k = 2^(L-1) leaves

**Time Complexity:** $O(n)$

**Space Complexity:** $O(k) = O(2^{L-1})$

---

### 3.4 Calculate Subtree Depth

**Function:** `Node.subtree_depth`

```python
@property
def subtree_depth(self):
    if self.is_leaf:
        return 1
    left_depth = self.left.subtree_depth if self.left else 0
    right_depth = self.right.subtree_depth if self.right else 0
    return 1 + max(left_depth, right_depth)
```

**Analysis:**
- Recursive post-order traversal
- Each node visited once

**Time Complexity:** $O(n)$ (full tree), $O(s)$ (subtree of size s)

**Space Complexity:** $O(h)$ for recursion stack

---

### 3.5 Calculate Total Tokens

**Function:** `Node.total_tokens`

```python
@property
def total_tokens(self):
    if self.is_leaf:
        return self.token_usage
    left = self.left.total_tokens if self.left else 0
    right = self.right.total_tokens if self.right else 0
    return self.token_usage + left + right
```

**Time Complexity:** $O(n)$

**Space Complexity:** $O(h)$

---

### 3.6 Expand Leaf Node

**Function:** `_expand_leaf(leaf)`

```python
def _expand_leaf(self, leaf):
    left_child = Node(id=self.node_counter, level=leaf.level + 1)
    right_child = Node(id=self.node_counter, level=leaf.level + 1)
    left_child.token_usage = leaf.token_usage // 2
    right_child.token_usage = leaf.token_usage - left_child.token_usage
    leaf.left = left_child
    leaf.right = right_child
    leaf.token_usage = 0
```

**Analysis:**
- Creates 2 nodes with constant operations

**Time Complexity:** $O(1)$

**Space Complexity:** $O(1)$ (2 new nodes)

---

## 4. Simulation Operations

### 4.1 Simulate Traffic

**Function:** `simulate_traffic()`

```python
def simulate_traffic(self):
    leaves = self.get_all_leaves()  # O(n)
    for leaf in leaves:             # O(k) iterations
        tokens = random.randint(min, max)  # O(1)
        leaf.token_usage += tokens  # O(1)
```

**Time Complexity:** $O(n) + O(k) = O(n)$

**Space Complexity:** $O(k)$ for leaves list

---

### 4.2 Balance Tree

**Function:** `balance_tree()`

```python
def balance_tree(self):
    leaves = self.get_all_leaves()  # O(n)
    for leaf in leaves:             # O(k) iterations
        if leaf.token_usage > threshold:
            self._expand_leaf(leaf)  # O(1)
```

**Time Complexity:** $O(n)$

**Space Complexity:** $O(k)$

---

### 4.3 Get Statistics

**Function:** `get_tree_stats()`

```python
def get_tree_stats(self):
    all_nodes = self.get_all_nodes()  # O(n)
    leaves = self.get_all_leaves()    # O(n)
    leaf_tokens = [leaf.token_usage for leaf in leaves]  # O(k)
    return {
        'total_nodes': len(all_nodes),    # O(1)
        'max_tokens': max(leaf_tokens),   # O(k)
        'min_tokens': min(leaf_tokens),   # O(k)
        'avg_tokens': sum(leaf_tokens) / len(leaves),  # O(k)
        'tree_depth': self.root.subtree_depth,  # O(n)
    }
```

**Time Complexity:** $O(n) + O(n) + O(k) + O(n) = O(n)$

**Space Complexity:** $O(n) + O(k)$

---

## 5. Balancing Strategies

### 5.1 Threshold Balancer

**Function:** `ThresholdBalancer.should_balance(leaf)`

```python
def should_balance(self, leaf):
    return leaf.token_usage > self.threshold
```

**Time Complexity:** $O(1)$

---

### 5.2 Proportional Balancer

**Function:** `ProportionalBalancer.should_balance(leaf)`

```python
def should_balance(self, leaf):
    proportion = leaf.token_usage / self._total_tokens
    return proportion > self.proportion_threshold
```

**Time Complexity:** $O(1)$ (assuming total_tokens pre-computed)

---

### 5.3 Weighted Distribution

**Function:** `WeightedBalancer.distribute_tokens(tokens)`

```python
def distribute_tokens(self, tokens):
    left = int(tokens * self.left_weight)
    right = tokens - left
    return left, right
```

**Time Complexity:** $O(1)$

---

## 6. Optimization Algorithms

### 6.1 LP Problem Setup

**Function:** `AgentAllocationOptimizer.build_problem()`

```python
# Create n*m decision variables
for agent_id in self.agents:      # m iterations
    for node_id in self.nodes:    # n iterations
        var = LpVariable(...)     # O(1)

# Objective function: sum over n*m terms
for (a, n), var in variables:     # n*m iterations
    cost = calculate_cost(a, n)   # O(1)
    objective += cost * var       # O(1)

# Constraint 1: each node gets one agent
for node_id in nodes:             # n iterations
    node_vars = [...]             # O(m)
    problem += sum(node_vars) == 1

# Constraint 2: agent capacity
for agent_id in agents:           # m iterations
    agent_vars = [...]            # O(n)
    problem += sum(agent_vars) <= cap

# Constraints 3,4: energy and time budgets
# Similar structure: O(n*m) each
```

**Time Complexity:**
- Variable creation: $O(n \cdot m)$
- Objective: $O(n \cdot m)$
- Node constraints: $O(n \cdot m)$
- Agent constraints: $O(m \cdot n)$
- Budget constraints: $O(n \cdot m)$

**Total Setup:** $O(n \cdot m)$

**Space Complexity:** $O(n \cdot m)$ for variables and constraints

---

### 6.2 LP Solving

**Function:** `AgentAllocationOptimizer.solve()`

The CBC solver uses branch-and-bound:

**Worst Case:** $O(2^{n \cdot m})$ (exponential for binary variables)

**Practical Performance:**
- LP relaxation: $O((n \cdot m)^{2.5})$ to $O((n \cdot m)^{3})$
- With good bounds: near-polynomial for typical instances

For 63 nodes × 16 agents = 1,008 variables:
- Typical solve time: 0.3-0.8 seconds

---

### 6.3 Sensitivity Analysis

**Function:** `SensitivityAnalyzer.run_full_analysis()`

```python
def analyze_energy_budget(steps=10):
    for i in range(steps):        # 10 iterations
        optimizer = Optimizer()   # O(n*m)
        result = optimizer.solve() # O(solve_time)
```

**Time Complexity:** $O(steps \times (n \cdot m + solve\_time))$

For full analysis (4 parameters, 10 steps each):
$O(40 \times solve\_time)$

---

## 7. Visualization Operations

### 7.1 Print Tree

**Function:** `print_tree()`

```python
def print_tree(self, node, prefix, is_left, is_root):
    # Process current node
    print(...)  # O(1)

    # Recursively print children
    for child in [node.left, node.right]:
        self.print_tree(child, ...)
```

**Time Complexity:** $O(n)$ (visits each node once)

**Space Complexity:** $O(h)$ for recursion + $O(h)$ for prefix string

---

### 7.2 Visualize Token Distribution

**Function:** `visualize_balance()`

```python
def visualize_balance(self):
    leaves = self.get_all_leaves()  # O(n)
    max_tokens = max(...)           # O(k)
    for leaf in sorted(leaves):     # O(k log k)
        print(bar_chart)            # O(1)
```

**Time Complexity:** $O(n) + O(k \log k)$

---

## 8. Scenario Simulations

### 8.1 Single Scenario

**Function:** `run_scenario()`

```python
for step in range(simulation_steps):  # S iterations
    tree.simulate_traffic()            # O(n)
    tree.balance()                     # O(n)
```

**Time Complexity:** $O(S \cdot n)$

Where S = simulation steps (default 20)

---

### 8.2 All 10 Scenarios

**Function:** `run_all_scenarios()`

```python
for scenario in scenarios:  # 10 iterations
    run_scenario(scenario)  # O(S * n)
```

**Time Complexity:** $O(10 \cdot S \cdot n) = O(S \cdot n)$

For default parameters: $O(20 \cdot 63) = O(1260)$ operations per scenario

---

## 9. Summary Table

| Operation | Time | Space |
|-----------|------|-------|
| Build Tree (L levels) | O(2^L) | O(2^L) |
| Get All Nodes | O(n) | O(n) |
| Get Leaves | O(n) | O(k) |
| Subtree Depth | O(n) | O(h) |
| Total Tokens | O(n) | O(h) |
| Expand Leaf | O(1) | O(1) |
| Simulate Traffic | O(n) | O(k) |
| Balance Tree | O(n) | O(k) |
| Get Statistics | O(n) | O(n) |
| Threshold Check | O(1) | O(1) |
| LP Setup | O(n·m) | O(n·m) |
| LP Solve | O(poly) practical | O(n·m) |
| Print Tree | O(n) | O(h) |
| Scenario (S steps) | O(S·n) | O(n) |

---

## 10. Asymptotic Bounds for 63-Node Tree

| Operation | Big-O | Actual (n=63) |
|-----------|-------|---------------|
| Tree Build | O(63) | ~63 ops |
| Traversal | O(63) | ~63 ops |
| Simulation Step | O(63) | ~63 ops |
| LP Setup | O(63×16) | ~1,008 ops |
| LP Solve | O(poly) | ~10⁵ ops |
| 10 Scenarios | O(10×20×63) | ~12,600 ops |

---

## 11. Scalability Analysis

### For L levels (n = 2^L - 1 nodes):

| L | Nodes | Tree Ops | LP Variables | LP Constraints |
|---|-------|----------|--------------|----------------|
| 4 | 15 | O(15) | 240 | ~50 |
| 5 | 31 | O(31) | 496 | ~80 |
| 6 | 63 | O(63) | 1,008 | ~130 |
| 7 | 127 | O(127) | 2,032 | ~200 |
| 8 | 255 | O(255) | 4,080 | ~330 |

**Conclusion:** All tree operations scale linearly. LP scales quadratically in problem size but remains tractable up to ~1000 nodes with modern solvers.
