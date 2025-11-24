# Frequency Normalization Reference

## Overview
This document shows how different frequency variations in the CSV are normalized to standard formats.

## Normalization Rules

### 1. Semi-Annual → `semi_annual`
- ✓ Semi-annual
- ✓ semi-annual
- ✓ SEMI-ANNUAL
- ✓ Semi Annual
- ✓ semi_annual

**Result:** All map to `semi_annual`

---

### 2. Monthly → `monthly`
- ✓ Monthly
- ✓ monthly
- ✓ MONTHLY
- ✓ Monthly + Event-driven
- ✓ Monthly during Apr–Aug
- ✓ Monthly during Apr–Sep
- ✓ Monthly during Apr-Aug, else Annual

**Result:** All map to `monthly`

**Note:** Compound frequencies extract the primary frequency. "Monthly during Apr–Aug, else Annual" becomes `monthly`.

---

### 3. Quarterly → `quarterly`
- ✓ Quarterly
- ✓ quarterly
- ✓ QUARTERLY
- ✓ Quarterly (official reset)
- ✓ Monthly during Apr–Sep, else Quarterly

**Result:** All map to `quarterly`

---

### 4. Annual → `annual`
- ✓ Annual
- ✓ annual
- ✓ ANNUAL
- ✓ Annual + Event-driven
- ✓ Annual (Budget cycle)
- ✓ Annual (Budget window) + Event-driven

**Result:** All map to `annual`

---

### 5. Weekly → `weekly`
- ✓ Weekly
- ✓ weekly
- ✓ WEEKLY
- ✓ Weekly (light sweep)

**Result:** All map to `weekly`

---

### 6. Bi-Weekly → `bi_weekly`
- ✓ Bi-weekly
- ✓ bi-weekly
- ✓ BI-WEEKLY
- ✓ Bi weekly
- ✓ BiWeekly
- ✓ biweekly
- ✓ Bi-weekly (light sweep)

**Result:** All map to `bi_weekly`

---

## Actual CSV Analysis

Based on the uploaded CSV (`AI-Pillar_Cluster_-_FINAL.csv`):

| Original Frequency | Normalized | Row Count |
|-------------------|------------|-----------|
| Semi-annual | `semi_annual` | 186 |
| Quarterly | `quarterly` | 82 |
| Quarterly (official reset) | `quarterly` | 3 |
| Monthly during Apr–Sep, else Quarterly | `quarterly` | 2 |
| Monthly | `monthly` | 55 |
| Monthly + Event-driven | `monthly` | 6 |
| Monthly during Apr–Aug, else Annual | `monthly` | 4 |
| Annual + Event-driven | `annual` | 11 |
| Annual | `annual` | 5 |
| Annual (Budget cycle) | `annual` | 3 |
| Annual (Budget window) + Event-driven | `annual` | 1 |
| Bi-weekly (light sweep) | `bi_weekly` | 11 |
| Weekly (light sweep) | `weekly` | 2 |

### Summary

**Total Rows:** 371

**Output Distribution:**
- `semi_annual`: 186 rows (50.1%)
- `quarterly`: 87 rows (23.5%)
- `monthly`: 65 rows (17.5%)
- `annual`: 20 rows (5.4%)
- `bi_weekly`: 11 rows (3.0%)
- `weekly`: 2 rows (0.5%)

---

## Special Cases Handled

### Compound Frequencies
When a frequency contains multiple components (e.g., "Annual + Event-driven"), the function extracts the **primary** frequency:
- "Annual + Event-driven" → `annual`
- "Monthly + Event-driven" → `monthly`

### Parenthetical Notes
Notes in parentheses are ignored, keeping the main frequency:
- "Quarterly (official reset)" → `quarterly`
- "Annual (Budget cycle)" → `annual`
- "Bi-weekly (light sweep)" → `bi_weekly`

### Conditional Frequencies
For seasonal or conditional frequencies, the function picks the primary one:
- "Monthly during Apr–Aug, else Annual" → `monthly`
- "Monthly during Apr–Sep, else Quarterly" → `quarterly`

### Case Insensitivity
All comparisons are case-insensitive:
- "SEMI-ANNUAL" = "Semi-annual" = "semi-annual" → `semi_annual`

### Whitespace Handling
Leading and trailing whitespace is automatically trimmed:
- "  Monthly  " → `monthly`

---

## Testing

Run the test script to validate normalization:
```bash
python test_standalone.py
```

Expected output:
```
✓ All tests PASSED!
✓ SUCCESS: All 371 rows successfully categorized
```

---

## Edge Cases

### Unknown Frequencies
If a frequency value doesn't match any known pattern:
- Convert to lowercase
- Replace spaces and hyphens with underscores
- Store in `INS/unknown/{epoch}/data.csv`

### Empty or Null Values
- Empty strings or NULL values → `unknown`
- Will be stored in `INS/unknown/{epoch}/data.csv`

---

## Validation

The function ensures:
1. ✅ No rows are lost during segregation
2. ✅ All rows sum to original count
3. ✅ Each row appears in exactly one output file
4. ✅ Original CSV structure is preserved (all columns intact)

---

## Adding New Frequencies

To support new frequency types:

1. Add to `FREQUENCY_MAPPING` in `main.py`:
   ```python
   FREQUENCY_MAPPING = {
       # ... existing mappings ...
       'new-frequency': 'new_frequency',
   }
   ```

2. Or add pattern matching:
   ```python
   elif 'new-pattern' in freq_lower:
       return 'new_frequency'
   ```

3. Test with `test_standalone.py`
4. Redeploy: `./deploy.sh`
