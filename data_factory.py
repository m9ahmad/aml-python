import networkx as nx
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Configuration
NUM_NODES = 5000
NUM_EDGES = 15000
START_DATE = datetime(2025, 1, 1)
CHANNELS = ['SWIFT', 'Crypto', 'Wire']
REGIONS = ['US', 'EU', 'AS', 'AF', 'SA']

def generate_base_graph():
    print("Generating base graph...")
    # Barabasi-Albert for realistic transaction networks
    G = nx.barabasi_albert_graph(NUM_NODES, 3) 
    
    # Needs to be directed for transactions
    DG = nx.DiGraph()
    DG.add_nodes_from(G.nodes())
    
    # Add directed edges
    edges = list(G.edges())
    random.shuffle(edges)
    # Ensure around 15k edges
    edges = edges[:NUM_EDGES] 
    for u, v in edges:
        if random.random() > 0.5:
            DG.add_edge(u, v)
        else:
            DG.add_edge(v, u)
            
    return DG

def inject_node_features(G):
    print("Injecting node features...")
    for n in G.nodes():
        G.nodes[n]['balance'] = round(random.uniform(100, 100000), 2)
        days_offset = random.randint(0, 365 * 5)
        G.nodes[n]['creation_date'] = (START_DATE - timedelta(days=days_offset)).strftime('%Y-%m-%d')
        G.nodes[n]['is_kyc_verified'] = random.random() > 0.2  # 80% verified
        G.nodes[n]['region_code'] = random.choice(REGIONS)
        G.nodes[n]['is_suspicious'] = False # Default label

def inject_edge_features(G):
    print("Injecting edge features...")
    for u, v in G.edges():
        G.edges[u, v]['amount'] = round(random.uniform(50, 5000), 2)
        days_offset = random.randint(0, 365)
        G.edges[u, v]['timestamp'] = (START_DATE + timedelta(days=days_offset)).strftime('%Y-%m-%d %H:%M:%S')
        G.edges[u, v]['channel'] = random.choice(CHANNELS)
        G.edges[u, v]['typology'] = 'None' # Clean by default

def inject_typologies(G):
    print("Injecting hard-coded typologies...")
    nodes = list(G.nodes())
    
    # 1. Structuring: 5 instances of $10k split into <$1k bursts.
    print(" - Structuring...")
    for _ in range(5):
        s, t = random.sample(nodes, 2)
        G.nodes[s]['is_suspicious'] = True
        G.nodes[t]['is_suspicious'] = True
        total = 10000
        while total > 0:
            burst = random.uniform(500, 999)
            if burst > total: burst = total
            total -= burst
            G.add_edge(s, t, amount=round(burst, 2), timestamp=(START_DATE + timedelta(days=random.randint(1,30))).strftime('%Y-%m-%d %H:%M:%S'), channel='Wire', typology='Structuring')

    # 2. Smurfing: 3 "Fan-in" clusters where 20 nodes feed 1 central node.
    print(" - Smurfing...")
    for _ in range(3):
        central = random.choice(nodes)
        smurfs = random.sample(nodes, 20)
        G.nodes[central]['is_suspicious'] = True
        for smurf in smurfs:
            G.nodes[smurf]['is_suspicious'] = True
            G.add_edge(smurf, central, amount=round(random.uniform(100, 500), 2), timestamp=(START_DATE + timedelta(days=random.randint(1,30))).strftime('%Y-%m-%d %H:%M:%S'), channel='Wire', typology='Smurfing')

    # 3. Circular Trades: 10 loops of A->B->C->A.
    print(" - Circular Trades...")
    for _ in range(10):
        a, b, c = random.sample(nodes, 3)
        G.nodes[a]['is_suspicious'] = True
        G.nodes[b]['is_suspicious'] = True
        G.nodes[c]['is_suspicious'] = True
        amt = round(random.uniform(5000, 20000), 2)
        G.add_edge(a, b, amount=amt, timestamp=(START_DATE + timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'), channel='SWIFT', typology='Circular Trade')
        G.add_edge(b, c, amount=amt, timestamp=(START_DATE + timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'), channel='SWIFT', typology='Circular Trade')
        G.add_edge(c, a, amount=amt, timestamp=(START_DATE + timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'), channel='SWIFT', typology='Circular Trade')

    # 4. Cuckoo Smurfing: 2 patterns of intercepted cross-border flows.
    print(" - Cuckoo Smurfing...")
    for _ in range(2):
        merchant_a, merchant_b, illicit_actor, victim = random.sample(nodes, 4)
        for n in [merchant_a, merchant_b, illicit_actor]: G.nodes[n]['is_suspicious'] = True
        # Legitimate intent: victim -> merchant_b (diverted to illicit_actor)
        amt = round(random.uniform(1000, 5000), 2)
        G.add_edge(victim, illicit_actor, amount=amt, timestamp=(START_DATE + timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S'), channel='Wire', typology='Cuckoo Smurfing')
        G.add_edge(merchant_a, merchant_b, amount=amt, timestamp=(START_DATE + timedelta(days=6)).strftime('%Y-%m-%d %H:%M:%S'), channel='Wire', typology='Cuckoo Smurfing')

    # 5. Peeling Chains: 5 wallets "peeling" small amounts to 100+ unique nodes.
    print(" - Peeling Chains...")
    for _ in range(5):
        core = random.choice(nodes)
        G.nodes[core]['is_suspicious'] = True
        leaves = random.sample(nodes, 105)
        remaining_balance = 500000
        current_node = core
        for leaf in leaves:
            G.nodes[leaf]['is_suspicious'] = True
            peel = round(random.uniform(10, 100), 2)
            if remaining_balance < peel: break
            G.add_edge(current_node, leaf, amount=peel, timestamp=(START_DATE + timedelta(days=random.randint(1,100))).strftime('%Y-%m-%d %H:%M:%S'), channel='Crypto', typology='Peeling Chain')
            remaining_balance -= peel
            next_node = random.choice(nodes)
            G.add_edge(current_node, next_node, amount=remaining_balance, timestamp=(START_DATE + timedelta(days=random.randint(1,100), hours=1)).strftime('%Y-%m-%d %H:%M:%S'), channel='Crypto', typology='Peeling Chain')
            current_node = next_node

    # 6. Asset Hopping: 5 sequences of Bank Exit -> Crypto Entry
    print(" - Asset Hopping...")
    for _ in range(5):
        a, b, c = random.sample(nodes, 3)
        G.nodes[a]['is_suspicious'] = True
        G.nodes[b]['is_suspicious'] = True
        G.nodes[c]['is_suspicious'] = True
        amt = round(random.uniform(10000, 50000), 2)
        ts = START_DATE + timedelta(days=random.randint(10, 50))
        G.add_edge(a, b, amount=amt, timestamp=ts.strftime('%Y-%m-%d %H:%M:%S'), channel='Wire', typology='Asset Hopping')
        G.add_edge(b, c, amount=amt, timestamp=(ts + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'), channel='Crypto', typology='Asset Hopping')

    # 7. Synthetic Clusters: 2 clusters of nodes with identical timing/behavior.
    print(" - Synthetic Clusters...")
    for _ in range(2):
        cluster_size = 5
        cluster_nodes = random.sample(nodes, cluster_size)
        target = random.choice(nodes)
        for cn in cluster_nodes: G.nodes[cn]['is_suspicious'] = True
        G.nodes[target]['is_suspicious'] = True
        amt = round(random.uniform(5000, 15000), 2)
        ts = START_DATE + timedelta(days=random.randint(20, 40))
        for n in cluster_nodes:
            G.add_edge(n, target, amount=amt, timestamp=ts.strftime('%Y-%m-%d %H:%M:%S'), channel='Crypto', typology='Synthetic Cluster')

    # 8. Trade-Based: 5 edges where amount deviates 300% from node average.
    print(" - Trade-Based / Over-invoicing...")
    for _ in range(5):
        s, t = random.sample(nodes, 2)
        G.nodes[s]['is_suspicious'] = True
        out_edges = G.out_edges(s, data=True)
        if len(out_edges) == 0:
            avg_amount = random.uniform(100, 500)
        else:
            avg_amount = np.mean([d.get('amount', 500) for u, v, d in out_edges])
        
        dev_amount = round(avg_amount * 4, 2)  # Deviates 300% (so 4x total)
        G.add_edge(s, t, amount=dev_amount, timestamp=(START_DATE + timedelta(days=25)).strftime('%Y-%m-%d %H:%M:%S'), channel='SWIFT', typology='Trade-Based')

    return G

def export_graph(G, output_dir):
    print(f"Exporting graph to {output_dir}...")
    os.makedirs(output_dir, exist_ok=True)
    
    # Export Nodes
    nodes_data = []
    for n, d in G.nodes(data=True):
        row = {'node_id': n}
        row.update(d)
        nodes_data.append(row)
    df_nodes = pd.DataFrame(nodes_data)
    df_nodes.to_parquet(os.path.join(output_dir, 'nodes.parquet'))
    
    # Export Edges
    edges_data = []
    for u, v, d in G.edges(data=True):
        row = {'source': u, 'target': v}
        row.update(d)
        edges_data.append(row)
    df_edges = pd.DataFrame(edges_data)
    df_edges.to_parquet(os.path.join(output_dir, 'edges.parquet'))
    
    print(f"Graph generated: {len(G.nodes())} nodes, {len(G.edges())} edges.")
    print(f"Suspicious Nodes vs Clean Nodes: {df_nodes['is_suspicious'].value_counts().to_dict()}")
    print("Files saved to:", output_dir)

if __name__ == "__main__":
    G = generate_base_graph()
    inject_node_features(G)
    inject_edge_features(G)
    G = inject_typologies(G)
    export_graph(G, '/Users/jumana/Desktop/aml-python/vigil_graph/data')
