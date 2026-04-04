import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

datasets = ['Davis', 'KIBA', 'DrugBank']
# Models to compare
models = ['DeepConv-DTI', 'MolTrans', 'MCAnet', 'MBG-DTI']
# Nice display names and colors
display_names = {'DeepConv-DTI': 'DeepConv-DTI', 'MolTrans': 'MolTrans', 'MCAnet': 'MCANet', 'MBG-DTI': 'MBG-DTI'}
colors = {'DeepConv-DTI': '#1f77b4', 'MolTrans': '#ff7f0e', 'MCAnet': '#2ca02c', 'MBG-DTI': '#d62728'}

base_dir = "."

fig, axes = plt.subplots(2, 3, figsize=(18, 11))
# Flatten axes for easier indexing if needed, but we'll address by [row, col]

def plot_curves():
    for col, ds in enumerate(datasets):
        # Top row: ROC
        ax_roc = axes[0, col]
        # Bottom row: PR
        ax_pr = axes[1, col]
        
        ax_roc.set_title(f'ROC Curve - {ds}', fontsize=16, fontweight='bold')
        ax_roc.set_xlabel('False Positive Rate', fontsize=14)
        ax_roc.set_ylabel('True Positive Rate', fontsize=14)
        ax_roc.grid(True, linestyle='--', alpha=0.6)
        
        ax_pr.set_title(f'PR Curve - {ds}', fontsize=16, fontweight='bold')
        ax_pr.set_xlabel('Recall', fontsize=14)
        ax_pr.set_ylabel('Precision', fontsize=14)
        ax_pr.grid(True, linestyle='--', alpha=0.6)
        
        for model in models:
            file_path = os.path.join(base_dir, ds, model, 'train_result', 'valid_best.csv')
            if not os.path.exists(file_path):
                print(f"Skipping {ds} {model}, file not found: {file_path}")
                continue
                
            try:
                df = pd.read_csv(file_path)
                y_true = df['Label'].values
                y_scores = df['Probability'].values
                
                # ROC
                fpr, tpr, _ = roc_curve(y_true, y_scores)
                roc_auc = auc(fpr, tpr)
                
                # PR
                precision, recall, _ = precision_recall_curve(y_true, y_scores)
                pr_auc = average_precision_score(y_true, y_scores)
                
                # Plot ROC
                label_roc = f"{display_names[model]} (AUC = {roc_auc:.4f})"
                if model == 'MBG-DTI':
                    ax_roc.plot(fpr, tpr, color=colors[model], label=label_roc, lw=2.5, zorder=10)
                else:
                    ax_roc.plot(fpr, tpr, color=colors[model], label=label_roc, lw=1.5, alpha=0.8)
                    
                # Plot PR
                label_pr = f"{display_names[model]} (AUPR = {pr_auc:.4f})"
                if model == 'MBG-DTI':
                    ax_pr.plot(recall, precision, color=colors[model], label=label_pr, lw=2.5, zorder=10)
                else:
                    ax_pr.plot(recall, precision, color=colors[model], label=label_pr, lw=1.5, alpha=0.8)
                    
            except Exception as e:
                print(f"Error processing {ds} {model}: {e}")
        
        ax_roc.plot([0, 1], [0, 1], 'k--', lw=1)
        ax_roc.legend(loc='lower right', fontsize=12)
        ax_pr.legend(loc='lower left', fontsize=12)
        
        # Adjust limits
        ax_roc.set_xlim([0.0, 1.0])
        ax_roc.set_ylim([0.0, 1.05])
        ax_pr.set_xlim([0.0, 1.0])
        ax_pr.set_ylim([0.0, 1.05])

plot_curves()
plt.tight_layout()
plt.savefig('dense_datasets_curves.png', dpi=300, bbox_inches='tight')
print("Saved plot to dense_datasets_curves.png")
