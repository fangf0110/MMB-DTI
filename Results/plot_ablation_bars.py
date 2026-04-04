import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Apply a global seaborn theme for scientific style, exactly mirroring the boxplots
sns.set_theme(style="whitegrid", rc={"axes.edgecolor": "0.15", "axes.linewidth": 1.25})

datasets = ['Davis', 'KIBA']
models = ['transformerbilstm', 'mambabilstmseqonly', 'MBG-DTI']
display_names = ['w/o Mamba', 'Seq-only', 'MMB-DTI']

# High contrast colors from previous selection
# Cyan-blue for w/o Mamba, Yellow-gold for Seq-only, Orange-Red for MBG-DTI
colors = ['#4DA8DA', '#F6CC33', '#FB6A3D']

metrics_to_read = ['ACC', 'F1', 'MCC', 'AUC']
metrics_names = ['ACC', 'F1', 'MCC', 'AUC']

base_dir = "d:\\Research\\MBG-DTI-Results\\Results"

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

for col, ds in enumerate(datasets):
    ax = axes[col]
    
    # Store metrics for this dataset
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
                
                avg_row = None
                for r in rows:
                    if r['Fold'] == 'Average':
                        avg_row = r
                        break
                if not avg_row:
                    avg_row = rows[-1]
                
                # ACC is out of 100 in train_log, others out of 1. Convert ACC to fraction.
                data[i, 0] = float(avg_row['ACC']) / 100.0
                data[i, 1] = float(avg_row['F1'])
                data[i, 2] = float(avg_row['MCC'])
                data[i, 3] = float(avg_row['AUC'])
        except Exception as e:
            print(f"Error processing {ds} {model}: {e}")
            
    # Grouped bar chart
    x = np.arange(len(metrics_names))
    width = 0.25  # the width of the bars
    
    # Plot each model's bars
    for i in range(len(models)):
        offset = (i - len(models)/2 + 0.5) * width
        rects = ax.bar(x + offset, data[i], width, label=display_names[i], color=colors[i], alpha=0.75, edgecolor='black', linewidth=0.8, zorder=3)
        
        # Add values on top of bars for MBG-DTI
        if i == 2: # MBG-DTI
            ax.bar_label(rects, padding=3, fmt='%.3f', fontsize=10, color='darkred', weight='bold')

    letter = chr(ord('a') + col)
    ax.set_title(f'({letter}) Ablation Study on {ds}', fontsize=15, fontweight='bold', pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics_names, fontsize=13)
    
    # Set Y-axis lower limit to zoom in
    all_nonzero = data[data > 0]
    min_val = np.min(all_nonzero) if len(all_nonzero) > 0 else 0
    y_lower = max(0.0, min_val - 0.05)
    y_upper = np.max(data) + 0.05
    ax.set_ylim([y_lower, min(1.05, y_upper)])
    ax.set_ylabel('Score', fontsize=13)

plt.tight_layout(rect=[0, 0.08, 1, 1], pad=2.0)

# Add a single figure-level legend
handles, labels = ax.get_legend_handles_labels()
fig.legend(handles, labels, loc='lower center', ncol=3, fontsize=14, bbox_to_anchor=(0.5, 0.02), frameon=True)

out_file = 'd:\\Research\\MBG-DTI-Results\\Results\\ablation_bars.png'
plt.savefig(out_file, dpi=300, bbox_inches='tight')
print(f"Saved grouped bar charts to {out_file}")
