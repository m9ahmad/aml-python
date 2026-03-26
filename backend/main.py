from fastapi import FastAPI
from pydantic import BaseModel
import random
import time

app = FastAPI(title="VIGIL.graph Backend API")

class ChatRequest(BaseModel):
    prompt: str

@app.get("/")
def read_root():
    return {"status": "VIGIL.graph is running."}

@app.get("/graph_sample")
def get_graph_sample():
    # Mocking a JSON graph sample to power the frontend quickly
    return {"nodes": 5000, "edges": 15000, "flagged": 142}

@app.post("/explain_typology")
def explain_typology(req: ChatRequest):
    time.sleep(1) # Simulate LLM thinking
    
    prompt_lower = req.prompt.lower()
    
    if "peeling chain" in prompt_lower:
        explanation = "Detected a **Peeling Chain** involving 102 sub-accounts. A central entity is methodically 'peeling' off small amounts to evade tracking, ultimately consolidating them into a high-risk crypto exchange."
    elif "structuring" in prompt_lower:
        explanation = "Detected **Structuring**. The actor split a $10,000 transaction into multiple <$1,000 bursts to bypass automated reporting thresholds."
    elif "smurfing" in prompt_lower:
        explanation = "Detected **Smurfing**. We observe a 'Fan-in' cluster where 20 distinct nodes are feeding smaller amounts into 1 central node."
    else:
        explanation = "GNN analysis indicates suspicious messaging patterns in this sub-graph, deviating from expected entity baselines."
        
    return {"reply": explanation}
