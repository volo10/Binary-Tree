# ADR-002: Threshold-Based Balancing Strategy

## Status
**Accepted** - January 2026

## Context

When leaves accumulate too many tokens, we need to redistribute load. Options include:

1. **No balancing:** Let leaves grow unbounded
2. **Periodic rebalancing:** Restructure entire tree periodically
3. **Threshold-based expansion:** Split overloaded leaves when threshold exceeded
4. **Proportional balancing:** Balance based on relative load

## Decision

We chose **Threshold-Based Expansion** as the primary strategy:

### Algorithm

```
for each leaf in tree:
    if leaf.tokens > threshold:
        expand_leaf(leaf)

def expand_leaf(leaf):
    left_tokens = leaf.tokens // 2
    right_tokens = leaf.tokens - left_tokens
    
    leaf.left = Node(tokens=left_tokens)
    leaf.right = Node(tokens=right_tokens)
    leaf.tokens = 0  # Internal nodes don't hold tokens
```

### Rationale

1. **Locality:** Only affects overloaded regions
2. **Simplicity:** Single threshold parameter
3. **Predictability:** Same load always triggers same response
4. **Efficiency:** O(1) per expansion

### Configuration

```yaml
tree:
  token_threshold: 100  # Trigger expansion at 100+ tokens
```

## Consequences

### Positive
- Simple to understand and configure
- Predictable behavior
- Efficient - only processes affected nodes
- Preserves total token count

### Negative
- May cause cascade of expansions
- Threshold requires tuning
- Doesn't consider global load distribution

### Mitigation

- Support multiple strategies (Proportional, Weighted)
- Configurable threshold
- Max depth limit prevents runaway expansion

## Mathematical Analysis

For uniform random traffic in range [5, 50]:
- Expected tokens per step: 27.5
- Steps to threshold (100): ~4 steps
- With 8 initial leaves, expect first expansion at step ~4

After expansion, load is halved per leaf, delaying next expansion.

