import os
import csv
import numpy as np
import matplotlib.pyplot as plt

datasets = ['Davis', 'KIBA', 'DrugBank']
# Models to compare
models = ['DeepConv-DTI', 'MolTrans', 'MCAnet', 'MBG-DTI']
display_names = ['DeepConv-DTI', 'MolTrans', 'MCANet', 'MBG-DTI']
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

metrics_to_read = ['ACC', 'F1', 'MCC', 'AUC']
metrics_names = ['ACC', 'F1', 'MCC', 'AUC']

base_dir = "."

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

for col, ds in enumerate(datasets):
    ax = axes[col]
    
    # Store metrics for this dataset
    # shape: (num_models, num_metrics)
    data = np.zeros((len(models), len(metrics_names)))
    
    for i, model in enumerate(models):
        file_path = os.path.join(base_dir, ds, model, 'train_result', 'train_log.csv')
        if not os.path.exists(file_path):
            print(f"Skipping {ds} {model}, file not found: {file_path}")
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                
                # Find Average row
                avg_row = None
                for r in rows:
                    if r['Fold'] == 'Average':
                        avg_row = r
                        break
                if not avg_row:
                    avg_row = rows[-1]
                
                # ACC is out of 100 in train_log, others out of 1
                data[i, 0] = float(avg_row['ACC']) / 100.0
                data[i, 1] = float(avg_row['F1'])
                data[i, 2] = float(avg_row['MCC'])
                data[i, 3] = float(avg_row['AUC'])
        except Exception as e:
            print(f"Error processing {ds} {model}: {e}")
            
    # Grouped bar chart
    x = np.arange(len(metrics_names))
    width = 0.2  # the width of the bars
    
    # Plot each model's bars
    for i in range(len(models)):
        offset = (i - len(models)/2 + 0.5) * width
        rects = ax.bar(x + offset, data[i], width, label=display_names[i], color=colors[i], edgecolor='black', linewidth=0.5, zorder=3)
        
        # Add values on top of bars for MBG-DTI to highlight it
        if i == 3: # MBG-DTI
            ax.bar_label(rects, padding=3, fmt='%.3f', fontsize=9, color='darkred', weight='bold')

    ax.set_title(f'Performance Comparison on {ds}', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics_names, fontsize=12)
    
    # Set Y-axis lower limit to zoom in
    all_nonzero = data[data > 0]
    min_val = np.min(all_nonzero) if len(all_nonzero) > 0 else 0
    y_lower = max(0.0, min_val - 0.05)
    # Give some headroom for labels
    y_upper = np.max(data) + 0.05
    ax.set_ylim([y_lower, min(1.05, y_upper)])
    ax.set_ylabel('Score', fontsize=12)
    
    ax.grid(axis='y', linestyle='--', alpha=0.7, zorder=0)
    if col == 2:
        # Only put legend on the last subplot to save space
        ax.legend(loc='lower right', fontsize=10)

plt.tight_layout()
plt.savefig('dense_datasets_bars.png', dpi=300, bbox_inches='tight')
print("Saved plot to dense_datasets_bars.png")
