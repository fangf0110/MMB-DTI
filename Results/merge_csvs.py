import os
import csv

results_dir = "."

# Find all datasets
datasets = [d for d in os.listdir(results_dir) if os.path.isdir(os.path.join(results_dir, d))]

for ds in datasets:
    ds_path = os.path.join(results_dir, ds)
    methods = [m for m in os.listdir(ds_path) if os.path.isdir(os.path.join(ds_path, m))]
    
    for method in methods:
        train_result_dir = os.path.join(ds_path, method, "train_result")
        if not os.path.exists(train_result_dir):
            continue
            
        # Files to merge
        files_to_merge = [f"{i}_valid_best.csv" for i in range(1, 6)]
        
        merged_data = []
        header = None
        
        all_exist = True
        for f_name in files_to_merge:
            file_path = os.path.join(train_result_dir, f_name)
            if not os.path.exists(file_path):
                all_exist = False
                break
        
        if not all_exist:
            continue
            
        for f_name in files_to_merge:
            file_path = os.path.join(train_result_dir, f_name)
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                if not rows:
                    continue
                if header is None:
                    header = rows[0]
                merged_data.extend(rows[1:])
                
        # Write to valid_best.csv
        out_path = os.path.join(train_result_dir, "valid_best.csv")
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(merged_data)
        
        print(f"Merged {len(files_to_merge)} files into {out_path} with {len(merged_data)} rows.")
