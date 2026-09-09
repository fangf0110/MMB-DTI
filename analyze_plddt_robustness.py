import torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer
import os
import json
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_squared_error, precision_recall_curve, auc
import numpy as np
import pandas as pd

from architectures import get_model
from dataset import DTIDataset, collate_dti

import argparse

def get_aupr(y_true, y_prob):
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    return auc(recall, precision)

def main():
    parser = argparse.ArgumentParser(description="Analyze pLDDT Robustness")
    parser.add_argument('--weights', type=str, required=True, help='Path to the model weights (e.g., cold start model)')
    parser.add_argument('--data', type=str, default='data/cold_start_splits/Davis/Cold-Target/test.txt', help='Path to the test data split')
    parser.add_argument('--plddt', type=str, default='plddt_scores.json', help='Path to pLDDT scores JSON')
    parser.add_argument('--out', type=str, default='plddt_robustness_bars.png', help='Output plot path')
    args = parser.parse_args()

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    weights_path = args.weights
    data_path = args.data
    plddt_path = args.plddt
    
    if not os.path.exists(weights_path):
        print(f"Weights file not found: {weights_path}")
        return
        
    if not os.path.exists(plddt_path):
        print(f"pLDDT scores file not found: {plddt_path}")
        return
    
    # Load pLDDT
    with open(plddt_path, 'r') as f:
        plddt_scores = json.load(f)
        
    print("Loading Tokenizers...")
    from architectures import default_smiles_model, default_esm_model
    smi_tokenizer = AutoTokenizer.from_pretrained(default_smiles_model, use_fast=False)
    prot_tokenizer = AutoTokenizer.from_pretrained(default_esm_model, use_fast=False)
    
    print("Loading Test Data...")
    # Read raw data to keep sequences in order
    sequences = []
    with open(data_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    _ = float(parts[-1])
                    seq = parts[-2]
                    smiles = parts[-3]
                    if len(smiles) >= 1 and len(seq) >= 1:
                        sequences.append(seq)
                except ValueError:
                    continue
                    
    dataset = DTIDataset(data_path, smi_tokenizer, prot_tokenizer, max_len_drug=128, max_len_prot=350)
    test_loader = DataLoader(dataset, batch_size=32, shuffle=False, collate_fn=collate_dti)
    
    print("Loading Model...")
    model = get_model('mamba_bilstm', drug_dim=256, prot_dim=512, hidden_dim=256).to(device)
    model.load_state_dict(torch.load(weights_path, map_location=device))
    model.eval()
    
    all_targets = []
    all_probs = []
    
    print("Running Inference...")
    with torch.no_grad():
        for batch in test_loader:
            d_input = tuple(x.to(device) if x is not None else None for x in batch['drug_input'])
            p_input = tuple(x.to(device) if x is not None else None for x in batch['prot_input'])
            labels = batch['labels'].to(device).unsqueeze(1)
            
            outputs = model(d_input, p_input)
            probs = torch.sigmoid(outputs)
            
            all_targets.extend(labels.cpu().numpy().flatten())
            all_probs.extend(probs.cpu().numpy().flatten())
            
    # Grouping
    results = []
    for seq, target, prob in zip(sequences, all_targets, all_probs):
        score = plddt_scores.get(seq)
        if score is not None:
            # ESMFold API returns pLDDT in range 0-1
            group = "High Confidence (pLDDT >= 85)" if score >= 0.85 else "Low Confidence (pLDDT < 85)"
            results.append({
                'Group': group,
                'Target': target,
                'Prob': prob,
                'pLDDT': score
            })
            
    df = pd.DataFrame(results)
    print(f"Total evaluated samples with pLDDT: {len(df)}")
    
    if len(df) == 0:
        print("No samples matched with pLDDT scores!")
        return
        
    # Calculate Metrics
    metrics_data = []
    for group in df['Group'].unique():
        group_df = df[df['Group'] == group]
        mse = mean_squared_error(group_df['Target'], group_df['Prob'])
        aupr = get_aupr(group_df['Target'], group_df['Prob'])
        metrics_data.append({'Group': group, 'Metric': 'MSE', 'Value': mse})
        metrics_data.append({'Group': group, 'Metric': 'AUPR', 'Value': aupr})
        print(f"{group} - MSE: {mse:.4f}, AUPR: {aupr:.4f} (Samples: {len(group_df)})")
        
    # Plotting
    metrics_df = pd.DataFrame(metrics_data)
    
    # Ensure both groups exist
    groups = df['Group'].unique()
    
    sns.set(style="whitegrid", font_scale=1.2)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    sns.barplot(data=metrics_df[metrics_df['Metric'] == 'AUPR'], x='Group', y='Value', ax=axes[0], palette=['#4C72B0', '#DD8452'], order=sorted(groups))
    axes[0].set_title('AUPR Comparison (Higher is better)')
    axes[0].set_ylim(0, 1.0)
    axes[0].set_ylabel('AUPR Score')
    
    sns.barplot(data=metrics_df[metrics_df['Metric'] == 'MSE'], x='Group', y='Value', ax=axes[1], palette=['#4C72B0', '#DD8452'], order=sorted(groups))
    axes[1].set_title('MSE Comparison (Lower is better)')
    axes[1].set_ylabel('Mean Squared Error')
    
    plt.suptitle(f'Structural Noise Robustness of MMB-DTI', y=1.05)
    plt.tight_layout()
    
    out_file = args.out
    plt.savefig(out_file, dpi=300, bbox_inches='tight')
    print(f"Saved plot to {out_file}")

if __name__ == "__main__":
    main()
