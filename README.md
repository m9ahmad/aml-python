# VIGIL.graph 
**2026 SOTA AML Detection & Forensic GNN Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch Geometric](https://img.shields.io/badge/GNN-PyTorch--Geometric-orange.svg)](https://pytorch-geometric.readthedocs.io/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)](https://streamlit.io/)

VIGIL.graph is a high-fidelity Anti-Money Laundering (AML) platform that moves beyond legacy transaction rules into **Graph-Based Intelligence**. It utilizes Graph Neural Networks (GNNs) to identify sophisticated laundering typologies like **Peeling Chains**, **Smurfing Clusters**, and **Circular Trading** in real-time.

---

## ✨ Key Features

- **🧠 The Brain (GNN Engine):** 2-layer GraphSAGE architecture built with PyTorch Geometric for high-precision Suspicion Scoring ($S$).
- **🔍 Neon Pathing:** Force-directed sub-graph visualization (The Glass Canvas) that highlights AML typologies in neon Amber/Orange.
- **💬 Agentic Sidekick:** A localized AI analyst sidebar that explains complex GNN alerts in plain investigator English.
- **🏗️ Data Factory:** A custom synthetic graph generator producing 5k nodes and 15k transactions with 8 specific "Truth" laundering injections.
- **⚖️ Explainable AI:** Implementation of `get_influence_path()` via GNNExplainer to trace the exact edges responsible for an alert.

![Dashboard Preview](assets/dashboard_preview.png)

## 🚀 Quick Start

### 1. Requirements
Ensure you have Python 3.10+ installed.

### 2. Environment Setup
```bash
# Clone the repository
git clone https://github.com/m9ahmad/aml-python.git
cd vigil-graph

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Generate Data & Train Model
```bash
# Generate the synthetic 5k node graph
python data_factory.py

# Train the GraphSAGE model on "Truth" labels
python train_model.py
```

### 4. Launch Dashboard
```bash
./run.sh
```
- **UI:** [http://localhost:8501](http://localhost:8501)
- **API:** [http://localhost:8000](http://localhost:8000)

---

## 📂 Project Structure

```text
vigil_graph/
├── backend/            # FastAPI - Agentic Sidekick logic
├── frontend/           # Streamlit - The Glass Canvas UI
├── models/             # PyTorch Geometric GNN Engine & pth files
├── data/               # Parquet exports of synthetic transactions
├── data_factory.py     # Synthetic topology generator
├── train_model.py      # GNN Training loop
└── run.sh              # Multi-process startup script
```

## 🛠️ Tech Stack

- **GNN Logic:** `torch_geometric`, `networkx`
- **Data:** `pandas`, `pyarrow`, `numpy`
- **Backend:** `fastapi`, `uvicorn`
- **Frontend:** `streamlit`, `streamlit-agraph` (D3.js integration)

---

## Aesthetic: 
The UI follows the **Antigravity** design system:
- **Primary:** Dark Mode (#0b0f19)
- **Accents:** Neon Orange (#fb923c), Amber Glare (#f97316)
- **Glassmorphism:** Sidebar blur (12px) with translucent borders.

---

## License
Distributed under the MIT License. See `LICENSE` for more information.

---
*Created by Mahad Ahmad as a SOTA 2026 AML demonstration.*
