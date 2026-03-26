import torch
import torch.nn.functional as F
from models.gnn_engine import AMLGraphSAGE, load_data
import os

def train():
    print("Initializing Training...")
    data, nodes_df, edges_df = load_data()
    
    # 80/20 Split
    num_nodes = data.num_nodes
    indices = torch.randperm(num_nodes)
    train_size = int(0.8 * num_nodes)
    train_mask = torch.zeros(num_nodes, dtype=torch.bool)
    test_mask = torch.zeros(num_nodes, dtype=torch.bool)
    train_mask[indices[:train_size]] = True
    test_mask[indices[train_size:]] = True
    
    model = AMLGraphSAGE(num_node_features=data.num_node_features)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01, weight_decay=5e-4)
    criterion = torch.nn.BCELoss()

    model.train()
    for epoch in range(1, 101):
        optimizer.zero_grad()
        out = model(data.x, data.edge_index)
        loss = criterion(out[train_mask], data.y[train_mask])
        loss.backward()
        optimizer.step()
        
        if epoch % 10 == 0:
            model.eval()
            pred = model(data.x, data.edge_index)
            test_loss = criterion(pred[test_mask], data.y[test_mask])
            print(f'Epoch: {epoch:03d}, Train Loss: {loss.item():.4f}, Test Loss: {test_loss.item():.4f}')
            model.train()

    # Save model
    model_path = '/Users/jumana/Desktop/aml-python/vigil_graph/models/aml_sage_v1.pth'
    torch.save(model.state_dict(), model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train()
