import os
import csv

datasets = {
    'Davis': 'Davis',
    'KIBA': 'KIBA',
    'DrugBank': 'DrugBank',
    'Enzyme': 'Enzymes',
    'ion_channel': 'Ion Channels',
    'GPCRs': 'GPCRs'
}
models = ['DeepConv-DTI', 'MolTrans', 'MCAnet', 'MBG-DTI']
metrics = ['ACC', 'Sn', 'Sp', 'Pre', 'F1', 'MCC', 'AUC']

results = {}

for ds_folder, ds_name in datasets.items():
    results[ds_name] = {}
    for model in models:
        path = os.path.join(ds_folder, model, 'train_result', 'train_log.csv')
        if os.path.exists(path):
            with open(path, 'r') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                
                avg_row = None
                for row in rows:
                    if row.get('Fold') == 'Average':
                        avg_row = row
                        break
                
                if not avg_row and rows:
                    avg_row = rows[-1]
                
                if avg_row:
                    res = {}
                    for m in metrics:
                        val = float(avg_row[m])
                        res[m] = val
                    results[ds_name][model] = res
        else:
            print(f"File not found: {path}")

# generate latex
latex = ""
latex += "\\begin{table*}[htbp]\n"
latex += "    \\centering\n"
latex += "    \\caption{Comparison of different methods on six datasets. Best results are highlighted in bold.}\n"
latex += "    \\label{tab:comparison}\n"
latex += "    \\resizebox{\\textwidth}{!}{\n"
latex += "    \\begin{tabular}{llccccccc}\n"
latex += "        \\toprule\n"
latex += "        \\textbf{Dataset} & \\textbf{Method} & \\textbf{ACC} & \\textbf{Sn} & \\textbf{Sp} & \\textbf{Pre} & \\textbf{F1} & \\textbf{MCC} & \\textbf{AUC} \\\\\n"
latex += "        \\midrule\n"

for i, ds_name in enumerate(datasets.values()):
    if i > 0:
        latex += "        \\midrule\n"
    
    # find best metric
    best = {m: -1.0 for m in metrics}
    for model in models:
        if model in results[ds_name]:
            for m in metrics:
                if results[ds_name][model][m] > best[m]:
                    best[m] = results[ds_name][model][m]
    
    for j, model in enumerate(models):
        rowStr = f"        "
        if j == 0:
            rowStr += f"\\multirow{{{len(models)}}}{{*}}{{{ds_name}}} "
        else:
            rowStr += "        "
        display_model = model
        if display_model == "MCAnet":
            display_model = "MCANet" # Use standard capitalization for paper
        rowStr += f"& {display_model} "
        
        if model in results[ds_name]:
            for m in metrics:
                val = results[ds_name][model][m]
                # Format to 4 decimal places
                val_str = f"{val:.4f}"
                if abs(val - best[m]) < 1e-6:
                    rowStr += f"& \\textbf{{{val_str}}} "
                else:
                    rowStr += f"& {val_str} "
        else:
            for m in metrics:
                rowStr += f"& - "
        rowStr += "\\\\\n"
        latex += rowStr

latex += "        \\bottomrule\n"
latex += "    \\end{tabular}\n"
latex += "    }\n"
latex += "\\end{table*}\n"

with open("comparison_table.tex", "w") as f:
    f.write(latex)

print(latex)
