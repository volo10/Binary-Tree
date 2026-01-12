# ADR-001: Binary Tree Data Structure

## Status
**Accepted** - January 2026

## Context

We need a data structure to represent a hierarchical traffic control system where:
1. Load should be distributed across multiple endpoints
2. Overloaded endpoints should be able to split
3. The structure should grow dynamically based on load
4. We need efficient traversal and statistics

### Alternatives Considered

| Structure | Pros | Cons |
|-----------|------|------|
| **Flat Array** | O(1) access, simple | No hierarchy, no dynamic growth |
| **Linked List** | Simple, dynamic | Linear traversal, no hierarchy |
| **Binary Tree** | Natural hierarchy, O(log n) operations, easy splitting | Potential imbalance |
| **B-Tree** | Self-balancing, multi-way | Complex implementation |
| **Graph** | Flexible connections | Complex balancing, cycles |

## Decision

We chose **Binary Tree** because:

1. **Natural Representation:** Traffic control naturally splits into two paths
2. **Simple Splitting:** Converting a leaf to internal node with two children is trivial
3. **Recursive Properties:** Token sums and depths calculate naturally via recursion
4. **Visual Clarity:** Binary trees are easy to visualize and understand
5. **Implementation Simplicity:** Clean dataclass-based implementation

### Implementation Details

```python
@dataclass
class Node:
    id: int
    level: int
    token_usage: int = 0
    left: Optional[Node] = None
    right: Optional[Node] = None
    parent: Optional[Node] = None
    
    @property
    def is_leaf(self) -> bool:
        return self.left is None and self.right is None
```

## Consequences

### Positive
- Clean, understandable code
- Easy visualization
- Natural fit for load splitting
- Efficient recursive operations

### Negative
- Tree may become unbalanced (mitigated by threshold balancing)
- Memory overhead for parent pointers
- Deep trees may cause stack overflow (mitigated by max_depth)

## References

1. Cormen, T. H., et al. (2009). "Introduction to Algorithms" - Binary Trees
2. Sedgewick, R. (2011). "Algorithms" - Tree structures

