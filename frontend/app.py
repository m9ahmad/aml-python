import streamlit as st
import pandas as pd
from streamlit_agraph import agraph, Node, Edge, Config
import requests
import json
import os

# --- PAGE CONFIG ---
st.set_page_config(page_title="VIGIL.graph", layout="wide", initial_sidebar_state="expanded")

# --- ANTIGRAVITY CSS ---
st.markdown("""
<style>
    /* Dark Mode Global Background */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }
    
    /* Neon Glow on primary elements */
    h1, h2, h3 {
        color: #fca5a5;
        text-shadow: 0 0 10px rgba(249, 115, 22, 0.7);
        font-weight: 300;
        letter-spacing: 2px;
    }
    
    /* Sidebar styling: Agentic Sidekick Glassmorphism */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(12px);
        border-right: 1px solid rgba(249, 115, 22, 0.3);
    }
    
    /* Widget boxes */
    .stMetric {
        background-color: rgba(30, 41, 59, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 10px;
    }

    [data-testid="stMetricValue"] {
        color: #fb923c !important;
        text-shadow: 0 0 5px rgba(251, 146, 60, 0.6);
    }
</style>
""", unsafe_allow_html=True)

st.title("VIGIL.graph")
st.markdown("### 2026 SOTA AML Detection Interface")

# --- SIDEBAR: THE AGENTIC SIDEKICK ---
st.sidebar.header("Agentic Sidekick")
st.sidebar.markdown("*Powered by Local GNN Explainability LLM*")

# Mock the chat interaction
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for chat in st.session_state.chat_history:
    with st.sidebar.chat_message(chat["role"]):
        st.markdown(chat["content"])

user_input = st.sidebar.chat_input("Ask the Sidekick about a typology...")
if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    with st.sidebar.chat_message("user"):
        st.markdown(user_input)
        
    try:
        # Call the local FastAPI backend
        response = requests.post("http://localhost:8000/explain_typology", json={"prompt": user_input})
        reply = response.json()["reply"]
    except:
        reply = "Backend API offline. (Ensure `uvicorn main:app` is running)."
        
    st.session_state.chat_history.append({"role": "assistant", "content": reply})
    with st.sidebar.chat_message("assistant"):
        st.markdown(reply)

# --- MAIN CONTENT: THE GLASS CANVAS ---
col1, col2, col3 = st.columns(3)
col1.metric("Nodes (Accounts)", "5,000", "+25 today")
col2.metric("Edges (Transactions)", "15,000", "+342 today")
col3.metric("High-Risk Typologies", "12", "Action Required")

st.markdown("---")

# Load graph data (mocking a sub-graph for rendering performance)
# Render amber/orange neon edges for flagged nodes
nodes = []
edges = []

# Mock data for rendering to keep it lightweight (instead of 5000 nodes)
# We render a "Peeling Chain" Sub-graph
nodes.append(Node(id="core", label="Core Wallet", size=25, color="#fb923c", font={"color": "white"}))
for i in range(1, 11):
    nodes.append(Node(id=f"leaf_{i}", label=f"Layer {i}", size=15, color="#fca5a5", font={"color": "white"}))
    edges.append(Edge(source="core", target=f"leaf_{i}", label="Peel", color="#f97316"))
    
# We render a "Smurfing" Sub-graph
nodes.append(Node(id="central", label="Central Account", size=30, color="#ef4444", font={"color": "white"}))
for j in range(1, 6):
    nodes.append(Node(id=f"smurf_{j}", label=f"Smurf {j}", size=10, color="#94a3b8", font={"color": "white"}))
    edges.append(Edge(source=f"smurf_{j}", target="central", label="Deposit", color="#f97316"))

config = Config(
    width=1000,
    height=500,
    directed=True,
    physics=True,
    hierarchical=False,
    nodeHighlightBehavior=True,
    highlightColor="#ffffff",
    collapsible=True,
    dark=True # Built-in dark mode settings
)

st.markdown("### The Glass Canvas: Force-Directed Sub-graphs")
return_value = agraph(nodes=nodes, edges=edges, config=config)

st.markdown("> **GNN Model Output:** Suspicion Scores ($S$) exceed 0.85 for 12 localized clusters. Highlighted edges represent the sub-graphs identified by `get_influence_path()`.")
