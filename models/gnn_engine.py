import torch
import torch.nn.functional as F
from torch_geometric.nn import SAGEConv
from torch_geometric.data import Data
from torch_geometric.explain import Explainer, GNNExplainer
import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import LabelEncoder, StandardScaler

class AMLGraphSAGE(torch.nn.Module):
    def __init__(self, num_node_features, hidden_channels=64, out_channels=1):
        super(AMLGraphSAGE, self).__init__()
        # 2-layer GraphSAGE
        self.conv1 = SAGEConv(num_node_features, hidden_channels)
        self.conv2 = SAGEConv(hidden_channels, out_channels)

    def forward(self, x, edge_index):
        # x: Node feature matrix 
        # edge_index: Graph connectivity matrix
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = F.dropout(x, p=0.5, training=self.training)
        x = self.conv2(x, edge_index)
        return torch.sigmoid(x) # Suspicion Score $S$

def load_data(data_dir='/Users/jumana/Desktop/aml-python/vigil_graph/data'):
    nodes_df = pd.read_parquet(os.path.join(data_dir, 'nodes.parquet'))
    edges_df = pd.read_parquet(os.path.join(data_dir, 'edges.parquet'))
    
    # Preprocess Node Features
    le_region = LabelEncoder()
    nodes_df['region_code_enc'] = le_region.fit_transform(nodes_df['region_code'])
    
    scaler = StandardScaler()
    nodes_df['balance_scaled'] = scaler.fit_transform(nodes_df[['balance']])
    nodes_df['is_kyc_verified'] = nodes_df['is_kyc_verified'].astype(float)
    
    # Generate node mapping
    node_mapping = {node_id: i for i, node_id in enumerate(nodes_df['node_id'])}
    
    x = torch.tensor(nodes_df[['balance_scaled', 'is_kyc_verified', 'region_code_enc']].values, dtype=torch.float)
    y = torch.tensor(nodes_df['is_suspicious'].astype(float).values, dtype=torch.float).view(-1, 1)
    
    # Preprocess Edges
    src = [node_mapping[u] for u in edges_df['source']]
    dst = [node_mapping[v] for v in edges_df['target']]
    edge_index = torch.tensor([src, dst], dtype=torch.long)
    
    # Optionally: edge features
    edges_df['amount_scaled'] = scaler.fit_transform(edges_df[['amount']])
    le_chan = LabelEncoder()
    edges_df['channel_enc'] = le_chan.fit_transform(edges_df['channel'])
    edge_attr = torch.tensor(edges_df[['amount_scaled', 'channel_enc']].values, dtype=torch.float)
    
    data = Data(x=x, edge_index=edge_index, edge_attr=edge_attr, y=y)
    
    return data, nodes_df, edges_df

def get_influence_path(model, data, node_idx):
    """
    Returns the specific sub-graph edges responsible for a high Suspicion Score 
    for the given node_idx using GNNExplainer.
    """
    explainer = Explainer(
        model=model,
        algorithm=GNNExplainer(epochs=200),
        explanation_type='model',
        node_mask_type='attributes',
        edge_mask_type='object',
        model_config=dict(
            mode='binary_classification',
            task_level='node',
            return_type='probs', 
        ),
    )
    
    # Generate explanation for the prediction of node `node_idx`
    explanation = explainer(data.x, data.edge_index, index=node_idx)
    
    # Get important edges (threshold the edge mask)
    edge_mask = explanation.edge_mask
    important_edges_indices = (edge_mask > 0.5).nonzero(as_tuple=True)[0]
    
    significant_edges = []
    for idx in important_edges_indices:
        u = data.edge_index[0, idx].item()
        v = data.edge_index[1, idx].item()
        weight = edge_mask[idx].item()
        significant_edges.append((u, v, weight))
        
    return significant_edges, explanation

if __name__ == "__main__":
    print("Loading synthetic graph...")
    data, nodes_df, edges_df = load_data()
    print(f"Data loaded: {data.num_nodes} nodes, {data.num_edges} edges.")
    
    model = AMLGraphSAGE(num_node_features=data.num_node_features)
    print("GraphSAGE Model initialized.")
    
    # We will defer actual training to Phase 4 / the main script,
    # but the architecture is ready.
