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
