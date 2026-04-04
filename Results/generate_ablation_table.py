import os
import csv
import pandas as pd

datasets = ['Davis', 'KIBA']
models = ['transformerbilstm', 'mambabilstmseqonly', 'MBG-DTI']
display_names = {
    'transformerbilstm': 'w/o Mamba (Trans-BiLSTM)',
    'mambabilstmseqonly': 'w/o 2D Graph (Seq-only)',
    'MBG-DTI': 'MBG-DTI (Proposed)'
}

base_dir = "d:\\Research\\MBG-DTI-Results\\Results"

print("\\begin{table*}[htbp]")
print("    \\centering")
print("    \\caption{Ablation study of MBG-DTI on Davis and KIBA datasets. Best results are highlighted in bold.}")
print("    \\label{tab:ablation}")
print("    \\resizebox{\\textwidth}{!}{")
print("    \\begin{tabular}{llccccccc}")
print("        \\toprule")
print("        \\textbf{Dataset} & \\textbf{Model Variant} & \\textbf{ACC} & \\textbf{Sn} & \\textbf{Sp} & \\textbf{Pre} & \\textbf{F1} & \\textbf{MCC} & \\textbf{AUC} \\\\")
print("        \\midrule")

for ds in datasets:
    # First line dataset name with multirow, others blank
    print(f"        \\multirow{{3}}{{*}}{{{ds}}}")
    for i, model in enumerate(models):
        file_path = os.path.join(base_dir, ds, model, 'train_result', 'train_log.csv')
        if not os.path.exists(file_path):
            print(f"        & {display_names[model]} & - & - & - & - & - & - & - \\\\")
            continue
            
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
            sn = float(avg_row['Sn'])
            sp = float(avg_row['Sp'])
            pre = float(avg_row['Pre'])
            f1 = float(avg_row['F1'])
            mcc = float(avg_row['MCC'])
            auc = float(avg_row['AUC'])
            
            # format values
            acc_str = f"{acc:.4f}"
            sn_str = f"{sn:.4f}"
            sp_str = f"{sp:.4f}"
            pre_str = f"{pre:.4f}"
            f1_str = f"{f1:.4f}"
            mcc_str = f"{mcc:.4f}"
            auc_str = f"{auc:.4f}"
            
            if model == 'MBG-DTI':
                acc_str = f"\\textbf{{{acc_str}}}"
                sn_str = f"\\textbf{{{sn_str}}}"
                sp_str = f"\\textbf{{{sp_str}}}"
                pre_str = f"\\textbf{{{pre_str}}}"
                f1_str = f"\\textbf{{{f1_str}}}"
                mcc_str = f"\\textbf{{{mcc_str}}}"
                auc_str = f"\\textbf{{{auc_str}}}"
                
            prefix = "        " if i == 0 else "                "
            print(f"{prefix}& {display_names[model]} & {acc_str} & {sn_str} & {sp_str} & {pre_str} & {f1_str} & {mcc_str} & {auc_str} \\\\")
            
    if ds != datasets[-1]:
        print("        \\midrule")

print("        \\bottomrule")
print("    \\end{tabular}")
print("    }")
print("\\end{table*}")
