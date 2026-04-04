import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

datasets = ['Davis', 'KIBA', 'DrugBank']
models = ['DeepConv-DTI', 'MolTrans', 'MCAnet', 'MBG-DTI']
display_names = ['DeepConv-DTI', 'MolTrans', 'MCANet', 'MMB-DTI']
model_map = dict(zip(models, display_names))

# Use colors inspired by arch.png but with significantly higher contrast and brightness
# DeepConv-DTI: Bright Cyan-Blue, MolTrans: Bright Yellow-Gold, MCANet: Bright Lime Green, MBG-DTI: Bright Orange-Red
colors = ['#4DA8DA', '#F6CC33', '#82D14C', '#FB6A3D']
color_palette = dict(zip(display_names, colors))

base_dir = os.path.dirname(os.path.abspath(__file__))

records = []

for ds in datasets:
    for i, model in enumerate(models):
        file_path = os.path.join(base_dir, ds, model, 'train_result', 'train_log.csv')
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            continue
        try:
            df = pd.read_csv(file_path)
            # Filter only numeric fold indices (1 through 5), omitting 'Average'
            df_folds = df[df['Fold'].astype(str).str.isdigit()]
            for _, row in df_folds.iterrows():
                acc = float(row['ACC'])
                # Some logs have ACC in percentage (e.g. 84.6), convert to 0~1
                if acc > 1.0:
                    acc /= 100.0
                    
                records.append({
                    'Dataset': ds,
                    'Model': model_map[model],
                    'Fold': row['Fold'],
                    'AUC': float(row['AUC']),
                    'ACC': acc,
                    'F1': float(row['F1']),
                    'MCC': float(row['MCC'])
                })
        except Exception as e:
            print(f"Error processing {ds} {model}: {e}")

df_all = pd.DataFrame(records)

# Apply a global seaborn theme for scientific style
sns.set_theme(style="whitegrid", rc={"axes.edgecolor": "0.15", "axes.linewidth": 1.25})

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

metrics = ['AUC', 'ACC', 'F1', 'MCC']
titles = ['AUC', 'Accuracy (ACC)', 'F1-Score', 'Matthews Correlation Coefficient (MCC)']

for i, metric in enumerate(metrics):
    row, col = divmod(i, 2)
    ax = axes[row, col]
    
    # Create Boxplot (which visually resembles a candlestick chart / K-line chart)
    sns.boxplot(
        data=df_all, 
        x='Dataset', 
        y=metric, 
        hue='Model', 
        palette=color_palette,
        ax=ax,
        width=0.7,
        linewidth=1.5,
        fliersize=5,
        boxprops=dict(alpha=0.85)
    )
    
    letter = chr(ord('a') + i)
    ax.set_title(f'({letter}) 5-Fold Variance of {titles[i]}', fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel('')
    ax.set_ylabel('Score', fontsize=12)
    
    # Extract handles from the first axis before removing legends
    if i == 0:
        handles, labels = ax.get_legend_handles_labels()
        
    # Remove all subplot legends
    if ax.get_legend() is not None:
        ax.get_legend().remove()

plt.tight_layout(rect=[0, 0.08, 1, 1], pad=2.0)

# Add a single figure-level legend at the bottom
fig.legend(handles, labels, loc='lower center', ncol=4, fontsize=13, bbox_to_anchor=(0.5, 0.02), frameon=True)

out_file = 'dense_datasets_boxplots.png'
plt.savefig(out_file, dpi=300, bbox_inches='tight')
print(f"Saved grouped boxplots to {out_file}")
