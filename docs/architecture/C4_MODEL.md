# C4 Model - System Architecture Documentation

## Level 1: System Context

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           System Context                                 │
└─────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────┐
                              │    User     │
                              │ (Developer) │
                              └──────┬──────┘
                                     │
                                     │ Runs simulations
                                     ▼
┌──────────────────┐         ┌───────────────┐         ┌──────────────────┐
│  Configuration   │────────▶│  Traffic Tree │────────▶│   Visualization  │
│  (YAML files)    │ Config  │    System     │ Output  │   (Terminal)     │
│                  │         │               │         │                  │
│ • default.yaml   │         │ Simulates     │         │ • Tree structure │
│ • stress.yaml    │         │ token-based   │         │ • Statistics     │
│                  │         │ load balancing│         │ • Bar charts     │
└──────────────────┘         └───────────────┘         └──────────────────┘
```

## Level 2: Container Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Traffic Tree System                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────┐    ┌────────────────┐    ┌────────────────────────┐ │
│  │      CLI       │    │     Config     │    │     Visualization      │ │
│  │   Container    │    │    Manager     │    │      Container         │ │
│  │                │    │                │    │                        │ │
│  │ • simulate cmd │    │ • YAML loader  │    │ • TreePrinter          │ │
│  │ • interactive  │    │ • Validation   │    │ • StatsDisplay         │ │
│  └───────┬────────┘    └───────┬────────┘    └────────────┬───────────┘ │
│          │                     │                          │             │
│          └─────────────────────┼──────────────────────────┘             │
│                                │                                         │
│                                ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                      Core Application                             │   │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────────┐  │   │
│  │  │    Tree     │  │  Simulation  │  │       Balancing         │  │   │
│  │  │  Container  │──▶│  Container   │──▶│       Container         │  │   │
│  │  │             │  │              │  │                         │  │   │
│  │  │ • Node      │  │ • Controller │  │ • ThresholdBalancer     │  │   │
│  │  │ • BinaryTree│  │ • Generator  │  │ • ProportionalBalancer  │  │   │
│  │  │ • Traversal │  │ • Statistics │  │ • WeightedBalancer      │  │   │
│  │  └─────────────┘  └──────────────┘  └─────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Level 3: Component Diagram

### Tree Container Components

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Tree Container                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                           Node                                   │    │
│  │                                                                  │    │
│  │  Data:                                                           │    │
│  │  • id: int - Unique identifier                                  │    │
│  │  • level: int - Depth in tree                                   │    │
│  │  • token_usage: int - Current tokens                            │    │
│  │  • left, right: Node - Children                                 │    │
│  │  • parent: Node - Parent reference                              │    │
│  │                                                                  │    │
│  │  Properties:                                                     │    │
│  │  • is_leaf → bool                                               │    │
│  │  • total_tokens → int (recursive sum)                           │    │
│  │  • subtree_depth → int                                          │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                          │                                               │
│                          ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                       BinaryTree                                 │    │
│  │                                                                  │    │
│  │  Methods:                                                        │    │
│  │  • build(levels) → BinaryTree                                   │    │
│  │  • get_leaves() → list[Node]                                    │    │
│  │  • get_all_nodes() → list[Node]                                 │    │
│  │  • add_children(node) → (Node, Node)                            │    │
│  │                                                                  │    │
│  │  Properties:                                                     │    │
│  │  • depth → int                                                  │    │
│  │  • node_count → int                                             │    │
│  │  • leaf_count → int                                             │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                          │                                               │
│                          ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      Traversal                                   │    │
│  │                                                                  │    │
│  │  Functions:                                                      │    │
│  │  • traverse_preorder(node) → Iterator[Node]                     │    │
│  │  • traverse_inorder(node) → Iterator[Node]                      │    │
│  │  • traverse_postorder(node) → Iterator[Node]                    │    │
│  │  • traverse_level_order(node) → Iterator[Node]                  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Level 4: Code Diagram

### Balancing Algorithm Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      Balancing Algorithm                                 │
└─────────────────────────────────────────────────────────────────────────┘

                    ┌─────────────────┐
                    │  Get all leaves │
                    └────────┬────────┘
                             │
                             ▼
              ┌──────────────────────────────┐
              │  For each leaf:              │
              │  tokens > threshold?         │
              └──────────────┬───────────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
              ▼                             ▼
        ┌───────────┐                 ┌───────────┐
        │    NO     │                 │    YES    │
        │   Skip    │                 │  Expand   │
        └───────────┘                 └─────┬─────┘
                                            │
                                            ▼
                                   ┌────────────────┐
                                   │ Create 2 children│
                                   └────────┬───────┘
                                            │
                                            ▼
                                   ┌────────────────┐
                                   │ Distribute tokens│
                                   │ left = T // 2   │
                                   │ right = T - left│
                                   └────────┬───────┘
                                            │
                                            ▼
                                   ┌────────────────┐
                                   │ Reset parent    │
                                   │ tokens to 0     │
                                   └────────────────┘


Expansion Example:

    Before:                      After:
    
       [50]                        [0]
         │                        /   \
        ...                    [25]   [25]
                              (new)   (new)
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Simulation Data Flow                              │
└─────────────────────────────────────────────────────────────────────────┘

                    ┌─────────────────┐
                    │     Config      │
                    │   (YAML file)   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Build Tree     │
                    │  (initial_levels)│
                    └────────┬────────┘
                             │
                             ▼
              ┌──────────────────────────────┐
              │       Simulation Loop        │
              │                              │
              │  ┌────────────────────────┐  │
              │  │   TokenGenerator       │  │
              │  │   (random tokens)      │  │
              │  └───────────┬────────────┘  │
              │              │               │
              │              ▼               │
              │  ┌────────────────────────┐  │
              │  │   Add to Leaves        │  │
              │  └───────────┬────────────┘  │
              │              │               │
              │              ▼               │
              │  ┌────────────────────────┐  │
              │  │   Check Threshold      │  │
              │  └───────────┬────────────┘  │
              │              │               │
              │              ▼               │
              │  ┌────────────────────────┐  │
              │  │   Balance if needed    │  │
              │  └───────────┬────────────┘  │
              │              │               │
              │              ▼               │
              │  ┌────────────────────────┐  │
              │  │   Update Statistics    │  │
              │  └────────────────────────┘  │
              │                              │
              └──────────────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   Visualization │
                    │   (Terminal)    │
                    └─────────────────┘
```

