#!/bin/bash
cd /Users/jumana/Desktop/aml-python/vigil_graph

# Activate environment if using one (we created venv earlier)
source venv/bin/activate

echo "[VIGIL.graph] Starting FastAPI Backend (Agentic Sidekick)..."
cd backend
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

sleep 2

echo "[VIGIL.graph] Starting Streamlit Frontend (The Glass Canvas)..."
cd ../frontend
streamlit run app.py --server.port 8501

# Trap Ctrl+C to kill both
trap "kill $BACKEND_PID; exit" INT
