import os
import random
import argparse

def split_cold_start(data_path, out_dir, dataset_name, test_ratio=0.2, seed=42):
    random.seed(seed)
    
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"Reading dataset from {data_path}...")
    with open(data_path, 'r') as f:
        lines = f.readlines()

    parsed_data = []
    unique_drugs = set()
    unique_targets = set()
    
    for line in lines:
        parts = line.strip().split()
        if len(parts) >= 4:
            smiles = parts[-3]
            seq = parts[-2]
            parsed_data.append({'line': line, 'smiles': smiles, 'seq': seq})
            unique_drugs.add(smiles)
            unique_targets.add(seq)

    unique_drugs = list(unique_drugs)
    unique_targets = list(unique_targets)
    
    random.shuffle(unique_drugs)
    random.shuffle(unique_targets)
    
    num_test_drugs = int(len(unique_drugs) * test_ratio)
    num_test_targets = int(len(unique_targets) * test_ratio)
    
    test_drugs = set(unique_drugs[:num_test_drugs])
    train_drugs = set(unique_drugs[num_test_drugs:])
    
    test_targets = set(unique_targets[:num_test_targets])
    train_targets = set(unique_targets[num_test_targets:])
    
    print(f"Total pairs: {len(parsed_data)}")
    print(f"Total unique drugs: {len(unique_drugs)} (Train: {len(train_drugs)}, Test: {len(test_drugs)})")
    print(f"Total unique targets: {len(unique_targets)} (Train: {len(train_targets)}, Test: {len(test_targets)})")

    # -----------------------------
    # 1. Cold-Drug Split
    # -----------------------------
    cold_drug_train = []
    cold_drug_test = []
    for item in parsed_data:
        if item['smiles'] in test_drugs:
            cold_drug_test.append(item['line'])
        else:
            cold_drug_train.append(item['line'])
            
    cold_drug_dir = os.path.join(out_dir, dataset_name, 'Cold-Drug')
    os.makedirs(cold_drug_dir, exist_ok=True)
    with open(os.path.join(cold_drug_dir, 'train.txt'), 'w') as f:
        f.writelines(cold_drug_train)
    with open(os.path.join(cold_drug_dir, 'test.txt'), 'w') as f:
        f.writelines(cold_drug_test)
    print(f"\n[Cold-Drug] Train samples: {len(cold_drug_train)}, Test samples: {len(cold_drug_test)}")

    # -----------------------------
    # 2. Cold-Target Split
    # -----------------------------
    cold_target_train = []
    cold_target_test = []
    for item in parsed_data:
        if item['seq'] in test_targets:
            cold_target_test.append(item['line'])
        else:
            cold_target_train.append(item['line'])
            
    cold_target_dir = os.path.join(out_dir, dataset_name, 'Cold-Target')
    os.makedirs(cold_target_dir, exist_ok=True)
    with open(os.path.join(cold_target_dir, 'train.txt'), 'w') as f:
        f.writelines(cold_target_train)
    with open(os.path.join(cold_target_dir, 'test.txt'), 'w') as f:
        f.writelines(cold_target_test)
    print(f"[Cold-Target] Train samples: {len(cold_target_train)}, Test samples: {len(cold_target_test)}")

    # -----------------------------
    # 3. Cold-Both Split (Cold Drug & Target)
    # -----------------------------
    cold_both_train = []
    cold_both_test = []
    for item in parsed_data:
        # Training set: both drug and target must be in train sets
        if item['smiles'] in train_drugs and item['seq'] in train_targets:
            cold_both_train.append(item['line'])
        # Testing set: both drug and target must be completely unseen (in test sets)
        elif item['smiles'] in test_drugs and item['seq'] in test_targets:
            cold_both_test.append(item['line'])
        # Pairs that cross over (e.g., seen drug + unseen target) are discarded 
        # for strict Cold-Both evaluation.

    cold_both_dir = os.path.join(out_dir, dataset_name, 'Cold-Both')
    os.makedirs(cold_both_dir, exist_ok=True)
    with open(os.path.join(cold_both_dir, 'train.txt'), 'w') as f:
        f.writelines(cold_both_train)
    with open(os.path.join(cold_both_dir, 'test.txt'), 'w') as f:
        f.writelines(cold_both_test)
    print(f"[Cold-Both] Train samples: {len(cold_both_train)}, Test samples: {len(cold_both_test)}")
    print(f"(Note: {len(parsed_data) - len(cold_both_train) - len(cold_both_test)} cross-over pairs were discarded for strict double-blind testing)")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Generate cold-start splits for DTI datasets.")
    parser.add_argument('--data_file', type=str, default='data/Davis.txt', help='Path to the dataset file (e.g., data/Davis.txt or data/KIBA.txt)')
    parser.add_argument('--out_dir', type=str, default='data/cold_start_splits', help='Output directory')
    parser.add_argument('--test_ratio', type=float, default=0.2, help='Ratio of testing data')
    parser.add_argument('--seed', type=int, default=42, help='Random seed')
    
    args = parser.parse_args()
    
    dataset_name = os.path.splitext(os.path.basename(args.data_file))[0]
    
    if os.path.exists(args.data_file):
        split_cold_start(args.data_file, args.out_dir, dataset_name, args.test_ratio, args.seed)
        print(f"\n✅ All cold-start splits for {dataset_name} generated successfully in: {args.out_dir}/")
    else:
        print(f"❌ Error: Cannot find {args.data_file}. Please check the path.")
