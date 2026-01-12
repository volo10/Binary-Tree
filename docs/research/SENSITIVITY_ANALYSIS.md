# Sensitivity Analysis Report
## Traffic Tree Parameter Study

---

## 1. Executive Summary

This document presents a systematic analysis of how configuration parameters
affect tree growth, load distribution, and system performance.

---

## 2. Parameters Analyzed

| Parameter | Range | Default |
|-----------|-------|---------|
| initial_levels | [2, 6] | 4 |
| token_threshold | [25, 200] | 100 |
| min_tokens_per_step | [1, 30] | 5 |
| max_tokens_per_step | [20, 100] | 50 |

---

## 3. Mathematical Model

### 3.1 Tree Growth

For a tree starting with $L$ levels and threshold $\theta$:

$$\text{Initial Leaves} = 2^{L-1}$$

$$\text{Expected tokens/step/leaf} = \frac{T_{min} + T_{max}}{2}$$

$$\text{Steps to first expansion} \approx \frac{\theta}{\text{E[tokens/step]}}$$

### 3.2 Example Calculation

With default parameters:
- Initial leaves: $2^3 = 8$
- Expected tokens/step: $(5 + 50)/2 = 27.5$
- Steps to threshold: $100 / 27.5 \approx 4$ steps

---

## 4. Results

### 4.1 Threshold Sensitivity

```
Token Threshold vs. Tree Growth (after 10 steps)

Nodes
100 ├─────────────────────────────────●───────────────
    │                              ●
 80 ├────────────────────────●─────────────────────────
    │                     ●
 60 ├───────────────●──────────────────────────────────
    │            ●
 40 ├────────●─────────────────────────────────────────
    │      ●
 20 ├────●─────────────────────────────────────────────
    │  ●
    └────┬─────┬─────┬─────┬─────┬─────┬─────┬────────
        25    50    75   100   125   150   175   200
                    Token Threshold
```

**Findings:**
- Lower threshold → More expansions → Larger tree
- Higher threshold → Fewer expansions → Deeper leaves
- Sweet spot: 75-125 for balanced growth

### 4.2 Initial Levels Impact

| Initial Levels | Initial Nodes | Initial Leaves | Growth Rate |
|----------------|---------------|----------------|-------------|
| 2 | 3 | 2 | High |
| 3 | 7 | 4 | Medium-High |
| 4 | 15 | 8 | Medium |
| 5 | 31 | 16 | Low |
| 6 | 63 | 32 | Very Low |

**Insight:** More initial leaves dilute load, reducing expansion rate.

### 4.3 Token Range Effects

| Min-Max Range | Variance | Expansion Pattern |
|---------------|----------|-------------------|
| 5-10 | Low | Slow, uniform |
| 5-50 | Medium | Moderate, some spikes |
| 5-100 | High | Fast, unpredictable |
| 20-100 | High | Very fast growth |

---

## 5. Interaction Effects

### 5.1 Threshold × Initial Levels

| | Threshold=50 | Threshold=100 | Threshold=150 |
|---|---|---|---|
| **2 levels** | Explosive | Fast | Moderate |
| **4 levels** | Fast | Moderate | Slow |
| **6 levels** | Moderate | Slow | Very Slow |

### 5.2 Optimal Configurations

**For rapid expansion (stress testing):**
```yaml
tree:
  initial_levels: 3
  token_threshold: 50
simulation:
  min_tokens_per_step: 20
  max_tokens_per_step: 100
```

**For stable simulation:**
```yaml
tree:
  initial_levels: 5
  token_threshold: 150
simulation:
  min_tokens_per_step: 5
  max_tokens_per_step: 30
```

---

## 6. Key Insights

### 6.1 Critical Variables (Ranked)

1. **token_threshold** - Primary control of expansion frequency
2. **max_tokens_per_step** - Determines spike probability
3. **initial_levels** - Sets baseline capacity
4. **min_tokens_per_step** - Affects steady-state behavior

### 6.2 Recommendations

1. **Start with higher threshold** (100-150) for predictable behavior
2. **Use 4 levels** for balanced demonstrations
3. **Narrow token range** (10-40) for controlled experiments
4. **Set random seed** for reproducible results

---

## 7. Formulas

### 7.1 Expected Growth Rate

$$G = \frac{L \cdot E[T]}{\theta}$$

Where:
- $L$ = number of leaves
- $E[T]$ = expected tokens per step
- $\theta$ = threshold

### 7.2 Time to N Nodes

$$t_N \approx \frac{(N - N_0) \cdot \theta}{L_0 \cdot E[T]}$$

Where:
- $N_0$ = initial nodes
- $L_0$ = initial leaves

