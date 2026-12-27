# MuleHunter

**Live demo:** https://mulehunter-64ev.onrender.com (free hosting, so the first visit may take about a minute to wake up)

**Graph AI that finds mule accounts and scam rings in digital payments, scores payments in real time, and is stress-tested against fraudsters that adapt.**

![Overview](docs/images/overview.png)

## The problem

Stolen money is rarely kept in one account. It is pushed through chains of "mule" accounts within minutes. Most fraud models score one payment at a time and miss this network pattern. Fraudsters also adapt, so a model trained on last month's tricks decays. Scams increasingly start as messages in Hindi, English or Hinglish.

## What it does

- **Simulator:** generates UPI-style payments with mule rings, legitimate lookalikes (bill splits, small shops, large transfers) and a `stealth` knob that makes fraud harder to spot.
- **Models:** LightGBM on account-history and network features, and a graph neural network (GINE) that classifies payments using account neighbourhoods.
- **Robustness tests:** detectors are trained at one stealth level, tested at others, and compared with training on a mix of levels (3 seeds).
- **Scoring API:** FastAPI service that keeps per-account history, scores each payment, and stores results in PostgreSQL.
- **Message checker:** scores SMS or chat messages in English, Hindi and Hinglish as scam, suspicious or safe, and lists the warning signs it found.
- **Dashboard:** alert queue, animated money-path graph, live scorer, message checker, adversarial lab and model results.

## Screenshots

| Payment scorer | Adversarial lab | Model results |
|---|---|---|
| ![Scorer](docs/images/scorer.png) | ![Lab](docs/images/lab.png) | ![Results](docs/images/results.png) |

## Results

All numbers come from time-based splits. Treat single-run numbers as early findings.

**IBM anti-money-laundering data** (5.08M payments, 0.1% laundering, single run)

| Model | PR-AUC | Fraud found in top 1% |
|---|---|---|
| LightGBM, single payment | 0.027 | 14.7% |
| LightGBM, plus account history | 0.221 | 53.9% |
| LightGBM, plus network features | 0.242 | 72.8% |
| Graph model (GNN) | 0.450 | 71.8% |

**Simulator: graph model PR-AUC when fraudsters get stealthier** (3 seeds, mean)

| Tested at stealth | Trained on normal rings | Trained on stealthy rings | Trained on a mix |
|---|---|---|---|
| 0.0 (blatant) | 0.997 | 0.677 | 1.000 |
| 0.6 | 0.948 | 0.899 | 0.941 |
| 0.8 | 0.922 | 0.937 | 0.937 |
| 1.0 (stealthiest) | 0.526 | 0.708 | 0.675 |

The graph model beats LightGBM at every stealth level. Training only on stealthy rings is unstable on easy rings, while mixed training keeps near-perfect accuracy on blatant rings and improves detection of stealthy ones. Full tables are in `docs/results.md`.

**Message checker:** 0.92 accuracy on message templates held out from training (synthetic data, so real-world accuracy will differ).

## Architecture

```
Simulator -> payments -> per-account history (feature store)
                              |
   LightGBM / GNN  ->  FastAPI  ->  PostgreSQL
   Message model   ->  /check_message
                              |
                  Dashboard (Cytoscape.js, Chart.js)
```

## Tech stack

Python, pandas, scikit-learn, LightGBM, PyTorch, PyTorch Geometric, FastAPI, SQLAlchemy, PostgreSQL, Docker Compose, Cytoscape.js, Chart.js, Google Colab (GPU training).

## Run it

**With Docker** (needs the model files and `data/sim_v2.csv`; see below to create them)
```bash
docker compose up --build
```
Open http://localhost:8000/ for the dashboard and http://localhost:8000/docs for the API.

**Without Docker**
```bash
git clone https://github.com/Aastha-lilhore/mulehunter.git
cd mulehunter
python -m venv .venv
.venv\Scripts\activate            # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python src/simulator.py           # creates data/sim_v2.csv
python src/train_model.py         # trains the payment model
python src/train_text.py          # trains the message model
python -m uvicorn --app-dir src api:app --reload
```
To fill the dashboard with alerts, run `python src/demo_replay.py` in a second terminal.

## Project structure

```
src/        simulator, features, model training, API, message checker, demo replay
static/     dashboard (single HTML page)
notebooks/  data exploration, GNN training, adversarial and multi-seed experiments (Colab)
docs/       results and screenshots
```

## Roadmap

- [x] Simulator with mule rings, lookalikes and stealth knob
- [x] LightGBM and GNN models, adversarial robustness and multi-seed experiments
- [x] Scoring API, PostgreSQL and Docker Compose
- [x] Dashboard with graph view, scorer, message checker and adversarial lab
- [x] Hinglish scam-message checker
- [ ] GNN ring detection as a batch job
- [x] Public deployment

## Limitations and ethics

Research prototype built on public and synthetic data only. No real customer data is used. Simulated fraud may not match real fraud behaviour, and the message model is trained on synthetic templates, so results show relative behaviour, not production accuracy.
