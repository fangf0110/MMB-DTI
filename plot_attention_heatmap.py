import torch
import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from transformers import AutoTokenizer
from architectures import get_model
from dataset import DTIDataset

def plot_heatmap():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")

    # 1. Load Tokenizers (Local Mode)
    print("Loading tokenizers from local directory...")
    from architectures import default_smiles_model, default_esm_model
    smi_tokenizer = AutoTokenizer.from_pretrained(default_smiles_model, use_fast=False)
    prot_tokenizer = AutoTokenizer.from_pretrained(default_esm_model, use_fast=False)

    # 2. Find a strong positive pair from Davis
    data_path = 'data/Davis.txt'
    best_pair = None
    max_label = -1
    
    # Let's find one of the highest affinity pairs
    with open(data_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    label = float(parts[-1])
                    seq = parts[-2]
                    smiles = parts[-3]
                    # Choose a reasonably sized protein for better visualization (not too huge)
                    if label > max_label and 100 < len(seq) < 500 and len(smiles) < 100:
                        max_label = label
                        best_pair = {'smiles': smiles, 'sequence': seq, 'label': label}
                except ValueError:
                    pass
                    
    if best_pair is None:
        print("No suitable pair found. Using a fallback.")
        return

    print(f"Selected Pair with Affinity (pKd): {best_pair['label']}")
    print(f"SMILES length: {len(best_pair['smiles'])}")
    print(f"Protein length: {len(best_pair['sequence'])}")

    # 3. Preprocess this pair using the dataset logic
    # We create a dummy file to use the dataset class easily
    with open('temp_dummy.txt', 'w') as f:
        f.write(f"ID ID {best_pair['smiles']} {best_pair['sequence']} {best_pair['label']}\n")
    
    dataset = DTIDataset('temp_dummy.txt', smi_tokenizer, prot_tokenizer, max_len_drug=128, max_len_prot=512)
    item = dataset[0]
    
    # Clean up
    os.remove('temp_dummy.txt')

    # Prepare inputs for model
    d_input = (item['drug_ids'].unsqueeze(0).to(device), item['drug_mask'].unsqueeze(0).to(device), item['drug_graph'].to(device))
    
    # We need to construct edge_index for the protein sequence as done in collate_fn
    l = item['prot_len']
    if l > 1:
        source = torch.arange(0, l - 1, dtype=torch.long)
        target = torch.arange(1, l, dtype=torch.long)
        edges = torch.stack([source, target], dim=0)
        edges_rev = torch.stack([target, source], dim=0)
        prot_edge_index = torch.cat([edges, edges_rev], dim=1).to(device)
    else:
        prot_edge_index = torch.empty((2, 0), dtype=torch.long).to(device)
        
    p_input = (item['prot_ids'].unsqueeze(0).to(device), item['prot_mask'].unsqueeze(0).to(device), prot_edge_index)

    # 4. Load Model
    print("Loading model and weights...")
    model = get_model('mambabilstm', drug_dim=256, prot_dim=512, hidden_dim=512, fine_tune=False).to(device)
    
    weight_path = r'MMB-DTI-Results\Results\Davis\MMB-DTI\train_result\model_fold_1.pth'
    if not os.path.exists(weight_path):
        # Fallback to current directory just in case it's run from somewhere else
        weight_path = r'd:\Research\FF\MMB-DTI\MMB-DTI-Results\Results\Davis\MMB-DTI\train_result\model_fold_1.pth'
        
    if os.path.exists(weight_path):
        model.load_state_dict(torch.load(weight_path, map_location=device))
        print("Weights loaded successfully.")
    else:
        print(f"Warning: Weights not found at {weight_path}. Proceeding with untrained model to test pipeline.")

    model.eval()

    # 5. Register Hook to extract attention matrix
    attention_matrix = {}
    def hook_fn(module, input, output):
        # bi_attention returns: context_d, context_p, scores
        # scores is (B, Ld, Lp)
        attention_matrix['scores'] = output[2].detach().cpu()[0] # Take first item in batch

    hook_handle = model.bi_attention.register_forward_hook(hook_fn)

    # 6. Forward Pass
    print("Running forward pass...")
    with torch.no_grad():
        pred_logit = model(d_input, p_input)
        pred_prob = torch.sigmoid(pred_logit).item()
        print(f"Predicted Probability: {pred_prob:.4f}")

    hook_handle.remove()
    
    # 7. Process Attention Matrix
    S = attention_matrix['scores'].numpy() # Shape: (128, 512)
    
    # Get actual lengths based on masks
    real_d_len = item['drug_mask'].sum().item()
    real_p_len = item['prot_mask'].sum().item()
    
    # Crop to real tokens (remove padding)
    S_real = S[:real_d_len, :real_p_len]
    
    # Decode tokens for labels
    drug_tokens = smi_tokenizer.convert_ids_to_tokens(item['drug_ids'][:real_d_len])
    prot_tokens = prot_tokenizer.convert_ids_to_tokens(item['prot_ids'][:real_p_len])
    
    # Remove special tokens (<s>, </s>, <pad>) if necessary to make it cleaner, but let's keep them for strict mapping first.
    
    # 8. Zoom in on Binding Pocket
    # Calculate sum of attention for each protein token
    prot_attention_sums = S_real.sum(axis=0)
    
    # Find a window of say 50 amino acids with the highest attention
    window_size = min(50, real_p_len)
    best_start = 0
    best_sum = -1
    for i in range(real_p_len - window_size + 1):
        current_sum = prot_attention_sums[i:i+window_size].sum()
        if current_sum > best_sum:
            best_sum = current_sum
            best_start = i
            
    best_end = best_start + window_size
    
    S_zoom = S_real[:, best_start:best_end]
    prot_tokens_zoom = prot_tokens[best_start:best_end]
    
    print(f"Zoomed in on protein residues {best_start} to {best_end}")

    # 9. Plotting
    print("Generating heatmap...")
    plt.figure(figsize=(16, 12))
    # 调大整体字体比例，适合论文插入
    sns.set(font_scale=1.5)
    
    ax = sns.heatmap(S_zoom, 
                     xticklabels=prot_tokens_zoom, 
                     yticklabels=drug_tokens, 
                     cmap='viridis',
                     cbar_kws={'label': 'Attention Score'})
                     
    # 单独加粗和放大标题与轴标签
    plt.title('Bidirectional Cross-Attention Heatmap (MMB-DTI)', fontsize=24, pad=20, fontweight='bold')
    plt.xlabel('Protein Sequence (Binding Pocket Region)', fontsize=20, labelpad=15, fontweight='bold')
    plt.ylabel('Drug SMILES Tokens', fontsize=20, labelpad=15, fontweight='bold')
    
    # 调整刻度标签的旋转和大小
    plt.xticks(rotation=45, fontsize=16)
    plt.yticks(rotation=0, fontsize=16)
    
    plt.tight_layout()
    output_path = 'attention_heatmap.png'
    plt.savefig(output_path, dpi=300)
    print(f"Heatmap saved to {output_path}")

if __name__ == '__main__':
    plot_heatmap()
