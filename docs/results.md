# Results (IBM HI-Small, time-based split)

| Model | PR-AUC | Recall in top 1% |
|---|---|---|
| LightGBM v1: single payment | 0.027 | 14.7% |
| LightGBM v2: + account history | 0.221 | 53.9% |
| LightGBM v3: + network features | 0.242 | 72.8% |
| GNN (GINE, 500 epochs) | 0.450 | 71.8% |

Note: single seed, light LightGBM settings. To be re-run fairly with several seeds.

## Colab run (different feature set, same split)

| Model | PR-AUC | Recall in top 1% |
|---|---|---|
| LightGBM (Colab features) | 0.384 | 74.4% |
| GNN | 0.450 | 71.8% |
| Blend: GNN 0.3 + LightGBM 0.7, rank average | 0.590 | 77.9% |

Note: blend weights tried on the test set, so exploratory. Needs validation-based selection and several seeds.

## Robustness to fraudster stealth (simulator v2), test PR-AUC / recall in top 1%

| Stealth | LGB trained at 0.6 | GNN trained at 0.6 | LGB adv-trained 0.9 | GNN adv-trained 0.9 |
|---|---|---|---|---|
| 0.0 | 0.639 / 96.3% | 1.000 / 100% | 0.114 / 36.0% | 0.964 / 100% |
| 0.3 | 0.683 / 94.0% | 0.978 / 99.4% | 0.253 / 58.7% | 0.893 / 96.9% |
| 0.6 | 0.613 / 86.2% | 0.939 / 97.5% | 0.438 / 77.6% | 0.904 / 97.5% |
| 0.8 | 0.559 / 76.3% | 0.913 / 97.1% | 0.511 / 76.5% | 0.933 / 97.1% |
| 1.0 | 0.182 / 39.2% | 0.481 / 65.2% | 0.287 / 49.5% | 0.757 / 85.3% |

Note: single seed, to be confirmed with several seeds.

## Multi-seed robustness (simulator v2, 3 seeds, test PR-AUC, mean ± std)

Graph model, by how the detector was trained:

| Tested at stealth | Normal rings (0.6) | Stealthy rings (0.9) | Mixed (0.3, 0.6, 0.9) |
|---|---|---|---|
| 0.0 | 0.997 ± 0.006 | 0.677 ± 0.221 | 1.000 ± 0.000 |
| 0.6 | 0.948 ± 0.013 | 0.899 ± 0.023 | 0.941 ± 0.006 |
| 0.8 | 0.922 ± 0.014 | 0.937 ± 0.023 | 0.937 ± 0.018 |
| 1.0 | 0.526 ± 0.022 | 0.708 ± 0.052 | 0.675 ± 0.068 |

LightGBM, same setup:

| Tested at stealth | Normal rings (0.6) | Stealthy rings (0.9) | Mixed (0.3, 0.6, 0.9) |
|---|---|---|---|
| 0.0 | 0.725 ± 0.059 | 0.141 ± 0.047 | 0.756 ± 0.072 |
| 0.6 | 0.642 ± 0.032 | 0.374 ± 0.008 | 0.615 ± 0.014 |
| 0.8 | 0.543 ± 0.041 | 0.486 ± 0.012 | 0.541 ± 0.048 |
| 1.0 | 0.144 ± 0.033 | 0.234 ± 0.021 | 0.185 ± 0.021 |

Raw results: docs/multiseed_results.csv. Three seeds only, so treat differences within one standard deviation as inconclusive.
