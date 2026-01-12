# ADR-003: Even Token Distribution on Expansion

## Status
**Accepted** - January 2026

## Context

When a leaf node expands, its tokens must be distributed to the new children. Options:

1. **All to one child:** Simple but creates immediate imbalance
2. **Even split (50/50):** Fair distribution
3. **Weighted split:** Configurable ratio
4. **Random split:** Adds variability

## Decision

We chose **Even Split (50/50)** as the default:

### Formula

$$T_{left} = \lfloor T / 2 \rfloor$$
$$T_{right} = T - T_{left}$$

This ensures:
- No tokens are lost: $T_{left} + T_{right} = T$
- Distribution is as fair as possible
- Deterministic behavior

### Implementation

```python
def distribute_tokens(self, tokens: int) -> tuple[int, int]:
    left = tokens // 2
    right = tokens - left
    return left, right
```

### Example

| Original Tokens | Left Child | Right Child |
|-----------------|------------|-------------|
| 100 | 50 | 50 |
| 101 | 50 | 51 |
| 150 | 75 | 75 |

## Consequences

### Positive
- Fair distribution
- Preserves total tokens
- Deterministic
- Simple to understand

### Negative
- Doesn't account for actual traffic patterns
- May not be optimal for all scenarios

### Alternative Strategies

The codebase also supports:

1. **WeightedBalancer:** Configurable left_weight (0-1)
   ```python
   balancer = WeightedBalancer(left_weight=0.7)
   # Distributes 70% to left, 30% to right
   ```

2. **ProportionalBalancer:** Based on global token distribution

## References

1. Load Balancing Algorithms literature
2. Distributed Systems: Principles and Paradigms (Tanenbaum)

