import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from math import pi

datasets = ['Davis', 'KIBA', 'DrugBank', 'Enzyme', 'ion_channel', 'GPCRs']
dataset_titles = ['Davis', 'KIBA', 'DrugBank', 'Enzymes', 'Ion Channels', 'GPCRs']

models = ['DeepConv-DTI', 'MolTrans', 'MCANet', 'MBG-DTI']
display_names = ['DeepConv-DTI', 'MolTrans', 'MCANet', 'MMB-DTI']
colors = ['#4DA8DA', '#F6CC33', '#82D14C', '#FB6A3D']

metrics = ['ACC', 'Sn', 'Sp', 'Pre', 'F1', 'MCC', 'AUC']
num_vars = len(metrics)

base_dir = "d:\\Research\\MBG-DTI-Results\\Results"

fig = plt.figure(figsize=(18, 10))

for ds_idx, ds in enumerate(datasets):
    # Determine the angle for each axis
    angles = [n / float(num_vars) * 2 * pi for n in range(num_vars)]
    angles += angles[:1]
    
    ax = plt.subplot(2, 3, ds_idx + 1, polar=True)
    
    # Set the first axis to be on top, and go clockwise
    ax.set_theta_offset(pi / 2)
    ax.set_theta_direction(-1)
    
    # Draw one axe per variable and add labels
    plt.xticks(angles[:-1], metrics, size=11, fontweight='bold')
    
    # Let y-limits adjust dynamically based on the dataset's performance range
    ax.set_rlabel_position(0)
    
    # Collect data for all models
    ds_data = []
    for model in models:
        # Handle MCANet dir name variation
        model_dir = model
        if model == 'MCANet':
            if os.path.exists(os.path.join(base_dir, ds, 'MCAnet')):
                model_dir = 'MCAnet'
                
        file_path = os.path.join(base_dir, ds, model_dir, 'train_result', 'train_log.csv')
        values = [0] * num_vars
        
        if os.path.exists(file_path):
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
                        
                    acc = float(avg_row['ACC'])
                    if acc > 1.0: acc /= 100.0
                    
                    # Try to fetch Sn, Specificity, etc. robustly
                    sn = float(avg_row.get('Sn', avg_row.get('Sensitivity', 0)))
                    sp = float(avg_row.get('Sp', avg_row.get('Specificity', 0)))
                    pre = float(avg_row.get('Pre', avg_row.get('Precision', 0)))
                    f1 = float(avg_row['F1'])
                    mcc = float(avg_row['MCC'])
                    auc = float(avg_row['AUC'])
                    
                    values = [acc, sn, sp, pre, f1, mcc, auc]
            except Exception as e:
                print(f"Error parsing metrics for {ds} {model}: {e}")
                
        ds_data.append(values)
        
    # Scale calculation for radar ticks
    flat_data = [val for sublist in ds_data for val in sublist]
    min_val = max(0, min(flat_data) - 0.1)
    max_val = min(1, max(flat_data) + 0.05)
    
    # Draw ylabels
    plt.yticks([min_val + (max_val - min_val) * i / 4 for i in range(1, 4)], 
               [f"{min_val + (max_val - min_val) * i / 4:.2f}" for i in range(1, 4)],
               color="grey", size=8)
    plt.ylim(min_val, max_val)

    # Plot data
    for i, model in enumerate(models):
        values = ds_data[i]
        values += values[:1]  # Complete the loop
        
        lw = 2.5 if model == 'MBG-DTI' else 1.5
        zorder = 10 if model == 'MBG-DTI' else 3
        
        ax.plot(angles, values, color=colors[i], linewidth=lw, linestyle='solid', label=display_names[i], zorder=zorder)
        ax.fill(angles, values, color=colors[i], alpha=0.1, zorder=zorder)
        
    letter = chr(ord('a') + ds_idx)
    plt.title(f'({letter}) {dataset_titles[ds_idx]}', size=15, fontweight='bold', y=1.1)

# Add global legend
handles, labels = ax.get_legend_handles_labels()
fig.legend(handles, labels, loc='lower center', ncol=4, fontsize=14, bbox_to_anchor=(0.5, 0.02), frameon=True)

plt.tight_layout(rect=[0, 0.08, 1, 1], pad=3.0)
out_file = 'd:\\Research\\MBG-DTI-Results\\Results\\radar_charts.png'
plt.savefig(out_file, dpi=300, bbox_inches='tight')
print(f"Saved radar charts to {out_file}")
