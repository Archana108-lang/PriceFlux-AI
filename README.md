# PriceFlux AI
### AI-Powered Dynamic Pricing and Revenue Optimization System

**Predict demand · Adapt prices · Maximize revenue**

![Python](https://img.shields.io/badge/Python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-API-009688) ![XGBoost](https://img.shields.io/badge/XGBoost-ML-orange) ![Random Forest](https://img.shields.io/badge/Random_Forest-ML-green) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red) ![SQLite](https://img.shields.io/badge/SQLite-Database-blue) ![Docker](https://img.shields.io/badge/Docker-Optional-2496ED)

[Overview](#01--project-overview) · [Features](#02--core-features) · [Screenshots](#03--application-screenshots) · [Setup](#07--getting-started) · [Models](#10--models-and-datasets) · [Explainability](#11--explainability-with-shap)

> **Prototype notice:** PriceFlux uses synthetic retail data, fictional brands and simulated competitor prices. Revenue estimates are model predictions, not actual sales or validated business uplift. INR is an assumed demonstration currency.

## 01 · Project overview

PriceFlux AI is a machine-learning-based retail pricing research system that estimates product demand and recommends selling prices using market signals, inventory and competitor prices. It combines XGBoost and Random Forest regression with constrained candidate-price optimization, an interactive dashboard and persistent pricing history.

Static pricing cannot readily respond to changes in customer interest, stock availability or competitive conditions. PriceFlux demonstrates how these signals can inform adaptive pricing while balancing projected revenue and inventory-related penalties.

| Objective | Implementation |
|---|---|
| Demand prediction | Average of XGBoost and Random Forest predictions |
| Dynamic pricing | Evaluate 21 candidate prices within configured bounds |
| Inventory awareness | Cap expected sales at available stock |
| Price elasticity | Estimate demand sensitivity across candidate prices |
| Transparency | SHAP feature contributions and decision summaries |
| Event-driven updates | Kafka producer and consumer worker |

## 02 · Core features

| Feature | Description |
|---|---|
| Product catalog | 50,000 synthetic SKUs searchable by SKU, name, brand or category |
| Market signals | Customer clicks, orders, inventory, competitor price, season and hour |
| Price comparison | Original, previous, optimized and simulated competitor prices |
| Demand forecasting | Regression-based demand estimates at candidate prices |
| Revenue optimization | Stock-capped revenue with unmet-demand and excess-stock penalties |
| Flash-sale detection | Rule-based detection with restricted price increases |
| Inventory indicators | Out-of-stock, low-stock and in-stock indicators |
| Explainable AI | SHAP contributions for XGBoost demand prediction |
| Pricing history | SQLite records, CSV export and individual record deletion |
| Web interface | Streamlit dashboard; FastAPI also serves a static HTML entry point |
| Monitoring | Prometheus metrics and optional Grafana service |
| Retraining | Regenerate model artifacts using the training command |

## 03 · Application screenshots

Add actual screenshots to `docs/images/` using the suggested filenames below. The image embeds are commented out until the corresponding files are available; remove the comment markers after adding each screenshot.

## 03 · Application screenshots

### 3.1 PriceFlux AI – Main Workspace

<img width="956" height="417" alt="Screenshot 2026-12-13 200940" src="https://github.com/user-attachments/assets/a23ebbb2-c635-4118-912f-f9d7565afd9d" />

### 3.2 Searchable Product Catalog and Inventory

<img width="953" height="413" alt="Screenshot 2026-12-13 201706" src="https://github.com/user-attachments/assets/1f1b2aeb-6a31-4d77-b019-3d998906bc79" />

### 3.3 Market Signals and Pricing Inputs

<img width="953" height="406" alt="Screenshot 2026-12-13 202443" src="https://github.com/user-attachments/assets/3de90f37-8b90-43a9-9990-b48893296c19" />

<img width="956" height="386" alt="Screenshot 2026-12-13 202603" src="https://github.com/user-attachments/assets/09e46598-fd8a-4e71-988c-4803469e4ac7" />


### 3.4 Optimization Results and Price Comparison

<img width="950" height="388" alt="Screenshot 2026-12-13 202732" src="https://github.com/user-attachments/assets/cc34a862-e934-4627-8120-d58e8b0d890c" />


### 3.5 Explainable AI — SHAP Analysis

<img width="934" height="310" alt="Screenshot 2026-12-13 202825" src="https://github.com/user-attachments/assets/258dff1e-227f-4246-a601-e332df086c7d" />

<img width="715" height="329" alt="Screenshot 2026-12-13 202917" src="https://github.com/user-attachments/assets/999bc1d3-85e4-4f17-97e3-129644220990" />

Dashboard values are synthetic inputs or model estimates, not measured commercial outcomes.

## 04 · Technology stack

| Component | Technology |
|---|---|
| Programming | Python 3.11 recommended |
| Machine learning | XGBoost, scikit-learn Random Forest |
| Data processing | NumPy, pandas |
| Model persistence | joblib |
| Backend | FastAPI, Pydantic, Uvicorn |
| Dashboard | Streamlit, custom CSS |
| Static web entry | HTML served by FastAPI (assets required) |
| Database | SQLite |
| Explainability | SHAP TreeExplainer |
| Event streaming | Apache Kafka, kafka-python |
| Cache | Redis (optional) |
| Monitoring | Prometheus client, Prometheus, Grafana |
| Deployment | Docker, Docker Compose |

## 05 · System architecture

```mermaid
flowchart TD
    A[Synthetic retail generator] --> B[Retail CSV and catalog metadata]
    B --> C[Model training]
    C --> D[XGBoost and Random Forest artifacts]
    E[Streamlit dashboard] --> F[FastAPI]
    H[Static web interface] --> F
    K[Simulated Kafka producer] --> L[Kafka market-signals topic]
    L --> M[Consumer worker]
    M --> F
    B --> F
    F --> G[Pricing optimization engine]
    D --> G
    G --> F
    F --> N[(SQLite history and state)]
    F --> O[(Optional Redis cache)]
    F --> P[SHAP explanation]
    F --> Q[Prometheus metrics]
    Q --> R[Grafana when configured]
```

## 06 · Project structure

```text
PriceFlux/
├── api.py
├── engine.py
├── catalog.py
├── streamlit_app.py
├── producer.py
├── worker.py
├── benchmark.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── static/                 # Required web assets; verify existing files
│   ├── index.html
│   └── products/           # Category placeholder images
├── monitoring/             # Required for optional monitoring services
│   ├── prometheus.yml
│   └── datasource.yml
├── data/                   # Generated at runtime
│   ├── retail.csv
│   ├── models.joblib
│   ├── metrics.json
│   └── history.db
├── docs/images/            # Suggested screenshot directory
└── README.md
```

The static and monitoring directories are referenced by the code but were not supplied for documentation review. Preserve them from the working repository. Use the original filenames `api.py` and `streamlit_app.py`, not upload suffixes.

## 07 · Getting started

### Prerequisites

- Python 3.11, pip and VS Code
- Windows PowerShell (commands below), or equivalent Linux/macOS shell
- Git (optional)
- Docker with Compose (optional, for infrastructure services)

Open the PriceFlux project folder in VS Code and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

Verify that `static/index.html` and the category images referenced in `catalog.py` exist. FastAPI requires the `static` directory at import time.

To generate a fresh synthetic catalog and train models explicitly:

```powershell
python engine.py --generate
python engine.py
```

The API also generates missing data and trains missing models on startup. Regenerating data does not automatically invalidate an existing model or saved SQLite state; retrain explicitly and back up old state when replacing datasets.

## 08 · Run the application

### Terminal 1 — FastAPI backend

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Wait for startup completion. First startup may take longer because of model training.

- Web interface: http://127.0.0.1:8000/ (requires HTML assets)
- Swagger documentation: http://127.0.0.1:8000/docs
- Metrics: http://127.0.0.1:8000/metrics

### Terminal 2 — Streamlit dashboard

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run streamlit_app.py
```

Open http://localhost:8501. Keep the API running in Terminal 1. No paid cloud service is required for this local workflow.

### Optional Docker Compose deployment

Verify the static assets and monitoring configuration files before starting the full stack. Stop conflicting local servers first.

```powershell
docker compose up --build -d
docker compose ps
```

| Service | Local address |
|---|---|
| FastAPI | http://localhost:8000 |
| Streamlit | http://localhost:8501 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

The Compose file starts the Kafka broker and worker but not the producer. To generate simulated events inside the Compose network:

```powershell
docker compose exec -e KAFKA_BOOTSTRAP=kafka:29092 worker python producer.py
```

Stop the producer with Ctrl+C. Stop the stack using `docker compose down`. Docker and infrastructure consume local computing resources; check applicable Docker Desktop licensing terms.

## 09 · Typical workflow

1. Start FastAPI and Streamlit.
2. Search for a product by SKU, name, brand or category.
3. Review its original price, current price, simulated competitor and inventory.
4. Enter market signals and select **Optimize and save price**.
5. Review optimized price, predicted demand, expected revenue and elasticity.
6. Compare previous and optimized price projections and stock availability.
7. Generate a SHAP explanation for the saved product state.
8. Review pricing history, export CSV or delete an individual record.

Deleting a history record does not revert the saved product price.

## 10 · Models and datasets

### Synthetic retail dataset

The default generator creates 50,000 SKUs (`SKU00000` to `SKU49999`) using NumPy seed 42. The catalog includes six categories: Electronics, Home & Kitchen, Fashion, Sports & Fitness, Office & Study, and Beauty & Care. Brands, product names and competitor marketplaces are fictional. Demand is generated using a mathematical simulation with random noise; it is not observed customer demand.

| Model input | Meaning |
|---|---|
| price | Current or candidate selling price |
| base_price | Reference price |
| competitor | Simulated competitor price |
| inventory | Available units |
| clicks | Customer interest signal |
| season | Seasonal demand multiplier |
| hour | Hour of day (0–23) |
| segment | Encoded segment (0–2) |
| recent_orders | Recent order count |
| demand | Synthetic target, not an input feature |

### Model configuration

| Model | Configuration |
|---|---|
| XGBoost Regressor | 100 estimators, maximum depth 5 |
| Random Forest Regressor | 60 estimators, maximum depth 12 |
| Ensemble | Equal-weight average of predictions |
| Evaluation | Random 80/20 split, seed 42; MAE per model |

### Pricing optimization

The engine evaluates 21 candidate prices. The normal lower bound is the greater of 75% of base price and 90% of current price. The upper bound is the smallest of 125% of base price, 110% of current price and 110% of competitor price. When bounds conflict, the engine falls back to the current price.

Flash-sale conditions are detected when clicks exceed 800 and recent orders exceed 30. The upper price bound is then additionally limited to 103% of current price.

Expected sales = minimum of stock and nonnegative predicted demand.

Decision score = projected revenue − unmet-demand penalty − excess-stock penalty.

The penalties are 0.15 × base price × unmet demand and 0.02 × base price × excess stock. With zero stock, the engine selects the candidate closest to the current price. Elasticity is estimated from log changes in predicted demand and price across the candidate endpoints; it is not a causal estimate.

## 11 · Explainability with SHAP

SHAP TreeExplainer calculates feature contributions for the XGBoost model using the saved product state. The dashboard ranks contributions by absolute magnitude and displays their direction in predicted demand units.

Positive values increase the model prediction relative to its SHAP baseline; negative values decrease it. SHAP does not explain the Random Forest model, the complete ensemble or the constrained pricing decision. The separate decision summary describes candidate prices, projected revenue and inventory trade-offs.

## 12 · API documentation

Interactive documentation: http://127.0.0.1:8000/docs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Static web entry |
| GET | `/skus` | Paginated SKU list |
| GET | `/catalog` | Search/filter product catalog |
| GET | `/product/{sku}` | Product details and saved state |
| POST | `/price/{sku}` | Optimize and persist a pricing decision |
| GET | `/history` | Latest 200 pricing records |
| DELETE | `/history/{id}` | Delete one history record |
| GET | `/explain/{sku}` | XGBoost SHAP contributions |
| GET | `/metrics` | Prometheus metrics |
| POST | `/reload` | Reload trained model artifacts |

Example PowerShell request:

```powershell
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/price/SKU00000' -ContentType 'application/json' -Body '{"clicks":500,"inventory":100,"recent_orders":20}'
```

This request changes the saved product state and adds a history record.

## 13 · Testing, evaluation and verification

Train and benchmark from the project root:

```powershell
python engine.py
Get-Content data/metrics.json
python benchmark.py
```

The benchmark samples 100 synthetic records and reports mean and p95 engine latency, predicted optimized revenue and a synthetic observed baseline. These revenue totals use different demand estimators and cannot establish causal revenue uplift. Engine latency is not end-to-end API latency.

| Metric | Current evidence |
|---|---|
| XGBoost MAE | Generated in `data/metrics.json` after training |
| Random Forest MAE | Generated in `data/metrics.json` after training |
| Mean and p95 latency | Generated by `benchmark.py` |
| Actual revenue uplift | Not validated |
| Actual stockout reduction | Not validated |

No measured numerical results were supplied for this README. Run the commands on your environment before reporting performance.

### Manual smoke-test checklist

- [ ] API starts and Swagger loads.
- [ ] Streamlit connects to the backend.
- [ ] Catalog search and pagination work.
- [ ] Product images and stock indicators display.
- [ ] Pricing decisions persist across restarts.
- [ ] Flash-sale and zero-stock cases behave as documented.
- [ ] SHAP contributions load.
- [ ] History export and confirmed deletion work.
- [ ] Optional Kafka worker, Redis and monitoring services work.

### Retraining and monitoring

Run `python engine.py` to retrain, then call `POST /reload` or restart the API. Prometheus exposes `pricing_updates_total`, `pricing_latency_seconds` and `pricing_flash_total`. Grafana visualization requires the appropriate datasource and dashboard configuration. Redis optionally stores recent price results for 60 seconds; the API does not currently read from that cache.

## 14 · Security and responsible data handling

- Keep secrets, private retail data, local databases and untrusted model artifacts out of Git.
- Load joblib artifacts only from trusted sources.
- Back up SQLite before changing datasets or deleting records.
- Keep the demo bound to localhost; add authentication, authorization, HTTPS and rate limits before exposing it publicly.
- Protect the pricing, deletion and model reload endpoints; authentication is not implemented in the supplied API.
- Validate pricing policies and fairness before using customer segments in real pricing.

## 15 · Known limitations

- Synthetic data cannot establish real-world forecast accuracy or commercial impact.
- Competitor prices and inventory snapshots are simulated or manually supplied, not live integrations.
- Demand estimates are regression outputs, not a time-series forecasting pipeline.
- Flash-sale detection uses fixed thresholds rather than a learned detector.
- Inventory awareness does not implement fulfillment or automatic stock deduction.
- SQLite and the single-broker Kafka configuration are development-oriented.
- No automatic scheduled retraining, drift detection or production SLA has been verified.
- Static assets, monitoring configuration, screenshots and runtime test results were not included in the reviewed uploads.

## 16 · Roadmap

- [ ] Integrate authorized real retail and competitor data sources.
- [ ] Add time-aware validation and demand forecasting over multiple horizons.
- [ ] Evaluate pricing policies with controlled experiments.
- [ ] Add automated retraining and drift monitoring.
- [ ] Strengthen authentication, audit trails and pricing governance.
- [ ] Add end-to-end tests, load testing and production monitoring dashboards.
- [ ] Evaluate fairness and customer impact of pricing decisions.

## 17 · Contributing

Create a feature branch, document changes, test the affected workflows and submit a pull request with reproducible results. Do not commit secrets, private data or untrusted model files.

## 18 · License

No license was supplied for review. Select an appropriate repository license before granting redistribution rights and verify third-party dependency and asset licenses.

---

**PriceFlux AI · Intelligent Pricing for Adaptive Retail**

Built for academic exploration of machine learning, demand prediction and revenue optimization.
