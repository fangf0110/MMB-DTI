import os
import csv
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

datasets = ['Enzyme', 'GPCRs', 'ion_channel']
dataset_titles = {'Enzyme': 'Enzymes', 'GPCRs': 'GPCRs', 'ion_channel': 'Ion Channels'}

models = ['DeepConv-DTI', 'MolTrans', 'MCANet', 'MBG-DTI']
display_names = {'DeepConv-DTI': 'DeepConv-DTI', 'MolTrans': 'MolTrans', 'MCANet': 'MCANet', 'MBG-DTI': 'MMB-DTI'}
colors = {'DeepConv-DTI': '#1f77b4', 'MolTrans': '#ff7f0e', 'MCANet': '#2ca02c', 'MBG-DTI': '#d62728'}

base_dir = os.path.dirname(os.path.abspath(__file__))

fig, axes = plt.subplots(2, 3, figsize=(18, 11))

def get_log_auc(ds, model_dir):
    file_path = os.path.join(base_dir, ds, model_dir, 'train_result', 'train_log.csv')
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            avg_row = None
            for r in rows:
                if r['Fold'] == 'Average':
                    avg_row = r
                    break
            if not avg_row:
                avg_row = rows[-1]
            return float(avg_row['AUC'])
    except:
        return None

def plot_curves():
    for col, ds in enumerate(datasets):
        # Top row: ROC
        ax_roc = axes[0, col]
        # Bottom row: PR
        ax_pr = axes[1, col]
        
        ds_display = dataset_titles[ds]
        
        roc_letter = chr(ord('a') + col)
        ax_roc.set_title(f'({roc_letter}) ROC Curve - {ds_display}', fontsize=16, fontweight='bold')
        ax_roc.set_xlabel('False Positive Rate', fontsize=14)
        ax_roc.set_ylabel('True Positive Rate', fontsize=14)
        ax_roc.grid(True, linestyle='--', alpha=0.6)
        
        pr_letter = chr(ord('a') + 3 + col)
        ax_pr.set_title(f'({pr_letter}) PR Curve - {ds_display}', fontsize=16, fontweight='bold')
        ax_pr.set_xlabel('Recall', fontsize=14)
        ax_pr.set_ylabel('Precision', fontsize=14)
        ax_pr.grid(True, linestyle='--', alpha=0.6)
        
        for base_model in models:
            # Handle directory name variations
            if base_model == 'MCANet':
                # Check which folder exists (MCAnet or MCANet)
                if os.path.exists(os.path.join(base_dir, ds, 'MCAnet')):
                    model_dir = 'MCAnet'
                else:
                    model_dir = 'MCANet'
            else:
                model_dir = base_model
                
            file_path = os.path.join(base_dir, ds, model_dir, 'train_result', 'valid_best.csv')
            if not os.path.exists(file_path):
                print(f"Skipping {ds} {base_model}, file not found: {file_path}")
                continue
                
            try:
                # Try to get EXACT AUC from train_log.csv to match table
                log_auc = get_log_auc(ds, model_dir)
                
                df = pd.read_csv(file_path)
                y_true = df['Label'].values
                y_scores = df['Probability'].values
                
                # ROC
                fpr, tpr, _ = roc_curve(y_true, y_scores)
                # Use log AUC for display if available, otherwise compute it
                roc_auc = log_auc if log_auc is not None else auc(fpr, tpr)
                
                # PR
                precision, recall, _ = precision_recall_curve(y_true, y_scores)
                pr_auc = average_precision_score(y_true, y_scores)
                
                # Plot ROC
                label_roc = f"{display_names[base_model]} (AUC = {roc_auc:.4f})"
                if base_model == 'MBG-DTI':
                    ax_roc.plot(fpr, tpr, color=colors[base_model], label=label_roc, lw=2.5, zorder=10)
                else:
                    ax_roc.plot(fpr, tpr, color=colors[base_model], label=label_roc, lw=1.5, alpha=0.8)
                    
                # Plot PR
                label_pr = f"{display_names[base_model]} (AUPR = {pr_auc:.4f})"
                if base_model == 'MBG-DTI':
                    ax_pr.plot(recall, precision, color=colors[base_model], label=label_pr, lw=2.5, zorder=10)
                else:
                    ax_pr.plot(recall, precision, color=colors[base_model], label=label_pr, lw=1.5, alpha=0.8)
                    
            except Exception as e:
                print(f"Error processing {ds} {base_model}: {e}")
        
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
out_file = 'target_datasets_curves.png'
plt.savefig(out_file, dpi=300, bbox_inches='tight')
print(f"Saved plot to {out_file}")
