# MuleHunter

**Graph AI that finds mule accounts and scam rings in digital payments, and is stress-tested against fraudsters that adapt.**

![Overview](docs/images/overview.png)

## The problem

Stolen money is rarely kept in one account. It is pushed through chains of "mule" accounts within minutes. Most fraud models score one payment at a time and miss this network pattern. Fraudsters also adapt, so a model trained on last month's tricks decays.

**Question:** can a graph-based detector catch mule rings early, stay robust as fraudsters adapt, and run as a real-time service?

## What it does

- **Simulator:** generates UPI-style payments with mule rings, legitimate lookalikes (bill splits, small shops, large transfers) and a `stealth` knob that makes fraud harder to spot.
- **Models:** LightGBM on account-history and network features, and a graph neural network (GINE) that classifies payments using account neighbourhoods.
- **Adversarial test:** detectors are trained at one stealth level and tested at others, then retrained on stealthier rings.
- **Scoring API:** FastAPI service that keeps per-account history, scores each payment, and stores results in a database.
- **Dashboard:** alert queue, animated money-path graph, live scorer, adversarial lab and model results.

## Screenshots

| Payment scorer | Adversarial lab | Model results |
|---|---|---|
| ![Scorer](docs/images/scorer.png) | ![Lab](docs/images/lab.png) | ![Results](docs/images/results.png) |

## Results

All numbers are from single runs with time-based splits, so treat them as early findings.

**IBM anti-money-laundering data** (5.08M payments, 0.1% laundering)

| Model | PR-AUC | Fraud found in top 1% |
|---|---|---|
| LightGBM, single payment | 0.027 | 14.7% |
| LightGBM, plus account history | 0.221 | 53.9% |
| LightGBM, plus network features | 0.242 | 72.8% |
| Graph model (GNN) | 0.450 | 71.8% |
| GNN and LightGBM blend | 0.590 | 77.9% |

**Simulator: robustness to fraudster stealth** (test PR-AUC)

| Stealth | GNN trained at 0.6 | LightGBM trained at 0.6 | GNN adversarially retrained (0.9) |
|---|---|---|---|
| 0.0 | 1.000 | 0.639 | 0.964 |
| 0.6 | 0.939 | 0.613 | 0.904 |
| 0.8 | 0.913 | 0.559 | 0.933 |
| 1.0 | 0.481 | 0.182 | 0.757 |

The graph model is more robust than the tabular model. Both collapse at full stealth, and retraining on stealthy rings recovers much of the loss at a small cost on easier rings.

## Architecture

```
Simulator -> payments -> Feature store (per-account history)
                              |
        LightGBM / GNN  ->  FastAPI /score  ->  SQLite (PostgreSQL planned)
                              |
                     Dashboard (Cytoscape.js, Chart.js)
```

## Tech stack

Python, pandas, scikit-learn, LightGBM, PyTorch, PyTorch Geometric, FastAPI, SQLAlchemy, SQLite, Cytoscape.js, Chart.js, Google Colab (GPU training).

## Run it locally

```bash
git clone https://github.com/Aastha-lilhore/mulehunter.git
cd mulehunter
python -m venv .venv
.venv\Scripts\activate            # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python src/simulator.py           # creates data/sim_v2.csv
python src/train_model.py         # trains and saves the LightGBM model
python -m uvicorn --app-dir src api:app --reload
```
Open http://127.0.0.1:8000/ for the dashboard and http://127.0.0.1:8000/docs for the API.
To fill the dashboard with alerts, run `python src/demo_replay.py` in a second terminal.

## Project structure

```
src/        simulator, features, model training, API, demo replay
static/     dashboard (single HTML page)
notebooks/  data exploration, GNN training and adversarial experiments (Colab)
docs/       results and screenshots
```

## Roadmap

- [x] Simulator with mule rings, lookalikes and stealth knob
- [x] LightGBM and GNN models, adversarial robustness experiments
- [x] Scoring API and dashboard
- [ ] LLM layer: Hinglish scam-message screening and case summaries
- [ ] Docker Compose with PostgreSQL and Redis
- [ ] Multi-seed experiments, mixed-stealth training, research paper
- [ ] Public deployment

## Limitations and ethics

Research prototype built on public and synthetic data only. No real customer data is used. Simulated fraud may not match real fraud behaviour, so results show relative robustness, not production accuracy.