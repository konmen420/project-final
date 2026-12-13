# Report Verification and Correction Log

## Summary of Issues Found and Fixes Applied

### 1. LaTeX Compilation Issues
- [ ] **Missing `xspace` package** - main.tex uses `\xspace` in custom commands but doesn't load the package
- [ ] **Undefined figure references** - `fig:goose_message_structure` referenced but not defined
- [ ] **Missing citation** - `chen2017cusum` cited in Chapter 6 but not in references.bib
- [ ] **Figure format mismatches** - LaTeX references `.pdf` figures but mostly `.png` and `.tex` (TikZ) exist

### 2. Statistical Inconsistencies (Critical)

#### Dataset Composition (Chapter 5, Table 1)
- **Reported**: 18,454 benign, 576 attack, 9 streams
- **Actual**: 18,598 benign, 432 attack, 6 streams
- **Explanation**: Naive dataset has 288 attack *packets* (144 frames × 2 retransmissions), Stealthy and Substation-Aware have 144 each. Total unique attacks = 432 frames. Report counts retransmissions as separate attacks in Naive.

#### Stream Count
- **Reported**: 9 streams throughout (Ch 5, Ch 8, Appendix A)
- **Actual**: 6 streams in processed data
- **Fix**: Update all references from 9 to 6 streams

#### Shapiro-Wilk Test Results
- **Reported**: 36 stream-feature combinations (9×4), all reject normality
- **Actual**: 6 streams × 4 features = 24 combinations, but 9 are constant (delta_stNum=0 for streams 1,3,5; delta_sqNum=1 for streams 1,3,5; packet_rate=1 for streams 1,3,5). Only 15 testable combinations.
- **All testable combinations DO reject normality (p < 0.05)**

#### Feature Statistics (Chapter 5, Table 2)
- **Reported**: delta_stNum mean=1.0, std=0.0; delta_sqNum mean=0.892, std=1.042; delta_T mean=2.145ms; packet_rate mean=8.47
- **Actual** (from benign-training.csv, 6 streams, 3736 packets):
  - delta_stNum: mostly 0 (mean≈0.002, std≈0.05)
  - delta_sqNum: varies by stream (0.25-1.0 mean, 0-16.5 std)
  - delta_T: mean≈1.93ms, std≈0.25ms
  - packet_rate: mean≈1.07, std≈0.55

#### Training-Calibration Split (Chapter 5, Table 4)
- **Reported**: 9 streams, 6,321 total benign, 4,422 fit, 1,899 calibration
- **Actual**: 6 streams, 3,736 fit (70% of benign-training), calibration from same file split

### 3. Algorithm Verification

#### Gaussian CUSUM (gaussian_cusum.py)
- ✅ k=0.5, h=5.0 (after calibration)
- ✅ σ floors: [1.0, 1.0, 0.001, 1.0]
- ✅ Dual S+/S- statistics per feature
- ✅ Max across 8 statistics (4 features × 2 directions)
- ✅ Reset on alarm
- ✅ Calibration FPR target 1%, achieved ~0.98%

#### Empirical CUSUM (empirical_cusum.py)
- ✅ k=1.5, h=5.0
- ✅ Empirical tail probability with Laplace smoothing
- ✅ Two-sided scoring (min of lower/upper tail)
- ✅ Single CUSUM statistic (A ≥ 0)
- ✅ Calibration FPR target 1%, achieved ~0.36%

#### Rule-Based (rule_based.py)
- ✅ MAC whitelist from benign training
- ✅ State jump > 50
- ✅ Replay: delta_stNum ≤ 0 AND sqNum == 0
- ✅ Flood: rate > 20 pps
- ✅ Logical OR combination

### 4. Results Verification

#### Overall Metrics (Chapter 8, Table 1) - VERIFIED against final_comparison.csv
| Method | TP | TN | FP | FN | Accuracy | Precision | Recall | F1 | FPR |
|--------|-----|-----|-----|-----|----------|-----------|--------|-----|-----|
| Rule-Based | 41 | 14,862 | 0 | 391 | 97.44% | 100.0% | 9.49% | 17.34% | 0.00% |
| Gaussian CUSUM | 365 | 14,512 | 350 | 67 | 97.27% | 51.05% | 84.49% | 63.64% | 2.35% |
| Empirical CUSUM | 196 | 14,656 | 206 | 236 | 97.11% | 48.76% | 45.37% | 47.00% | 1.39% |

**VERIFIED** - Matches exactly.

#### Per-Dataset Metrics - VERIFIED
- Naive: Rule 11/144, Gaussian 144/144, Empirical 72/144 ✓
- Stealthy: Rule 30/144, Gaussian 95/144, Empirical 51/144 ✓
- Substation-Aware: Rule 0/144, Gaussian 126/144, Empirical 73/144 ✓

#### Calibration FPR - VERIFIED
- Gaussian CUSUM: 0.98% calibration, 1.75% benign test ✓
- Empirical CUSUM: 0.36% calibration, 0.97% benign test ✓

### 5. Missing Directories for Overleaf Compatibility
- [ ] Create `Major_Project_Report/source_code/` with all .py files
- [ ] Create `Major_Project_Report/results_data/` with all CSV results

### 6. Architecture Figures
- TikZ source files exist (.tex) but need to be compiled to PDF
- Figures referenced in Ch 4: sdn_security_framework, network_architecture, rule_based_flowchart, gaussian_cusum_flowchart, empirical_cusum_flowchart, system_workflow
- Figures referenced in Ch 5,8: feature_distributions, feature_histograms, feature_qqplots, overall_performance, attack_detection_rate, fpr_analysis, detected_vs_missed, confusion_matrices, gaussian_cusum_evolution, empirical_cusum_evolution

---

## Correction Plan

1. **Add xspace package** to main.tex
2. **Fix all statistical numbers** in Chapters 5, 8, and Appendices A, C to match actual data (6 streams, correct counts, correct feature stats)
3. **Fix Shapiro-Wilk table** to show 6 streams, 15 testable combinations, all reject normality
4. **Fix feature statistics table** with actual computed values
5. **Fix training-calibration split table** with actual numbers
6. **Add missing citation** chen2017cusum to references.bib (or fix citation to chen2017anomaly)
7. **Fix undefined figure** fig:goose_message_structure (remove reference or add figure)
8. **Update figure paths** to use existing PNG files or compile TikZ to PDF
9. **Create source_code and results_data directories** for Overleaf
10. **Copy all figures** to Major_Project_Report/figures/ as PDF (convert PNG to PDF where needed)
11. **Verify all chapter cross-references** work
12. **Generate final ZIP** for Overleaf

---

## Files to Modify

### LaTeX Source Files:
- main.tex (add xspace)
- chapters/05_dataset_preprocessing.tex (fix all stats)
- chapters/08_results.tex (fix stream count, stats)
- chapters/06_methodology.tex (fix citation)
- chapters/04_system_architecture.tex (fix figure ref)
- appendices/appendix_a.tex (fix dataset stats)
- appendices/appendix_c.tex (fix results tables)
- references.bib (add missing citation)

### Python/Scripts:
- generate_docx.py (may need updates for corrected stats)

### Directory Structure:
- Create Major_Project_Report/source_code/
- Create Major_Project_Report/results_data/
- Copy figures to Major_Project_Report/figures/ as PDF

---

## Verification Checklist (Post-Fix)
- [ ] LaTeX compiles without errors on Overleaf
- [ ] All figure references resolve
- [ ] All citations resolve
- [ ] All numerical claims match source CSV data
- [ ] Algorithm descriptions match Python implementations
- [ ] DOCX generation works with corrected data
- [ ] ZIP archive contains all necessary files for Overleaf