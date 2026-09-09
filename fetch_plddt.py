import os
import json
import requests
import concurrent.futures

DATA_PATH = "data/Davis.txt"
OUTPUT_FILE = "plddt_scores.json"
API_URL = "https://api.esmatlas.com/foldSequence/v1/pdb/"

def extract_unique_proteins(file_path):
    proteins = set()
    with open(file_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    seq = parts[-2]
                    # basic validation
                    if len(seq) > 10:
                        proteins.add(seq)
                except Exception:
                    pass
    return list(proteins)

def fetch_plddt(seq):
    try:
        response = requests.post(API_URL, data=seq, verify=False, timeout=60)
        if response.status_code == 200:
            pdb_text = response.text
            plddt_scores = []
            for line in pdb_text.split('\n'):
                if line.startswith('ATOM') and 'CA' in line[12:16]:
                    # PDB standard: B-factor is columns 61-66 (index 60:66)
                    try:
                        bfactor = float(line[60:66].strip())
                        plddt_scores.append(bfactor)
                    except ValueError:
                        continue
            
            if plddt_scores:
                mean_plddt = sum(plddt_scores) / len(plddt_scores)
                return seq, mean_plddt
            else:
                return seq, None
        else:
            return seq, None
    except Exception as e:
        return seq, None

def main():
    print(f"Loading unique proteins from {DATA_PATH}...")
    proteins = extract_unique_proteins(DATA_PATH)
    print(f"Found {len(proteins)} unique proteins.")
    
    # Load existing cache if any
    plddt_cache = {}
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r') as f:
            plddt_cache = json.load(f)
            
    proteins_to_fetch = [p for p in proteins if p not in plddt_cache or plddt_cache[p] is None]
    print(f"Proteins left to fetch: {len(proteins_to_fetch)}")
    
    if len(proteins_to_fetch) > 0:
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # ESMFold API is fast but has rate limits, limit max_workers
        max_workers = 10
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(fetch_plddt, seq): seq for seq in proteins_to_fetch}
            completed = 0
            for future in concurrent.futures.as_completed(futures):
                completed += 1
                seq, score = future.result()
                if score is not None:
                    plddt_cache[seq] = score
                if completed % 10 == 0 or completed == len(futures):
                    print(f"Fetched {completed}/{len(futures)} proteins...")
                    
        # Save updated cache
        with open(OUTPUT_FILE, 'w') as f:
            json.dump(plddt_cache, f, indent=4)
            
    # Print stats
    valid_scores = [v for v in plddt_cache.values() if v is not None]
    if valid_scores:
        print(f"Successfully retrieved scores for {len(valid_scores)} proteins.")
        print(f"Average pLDDT across all proteins: {sum(valid_scores)/len(valid_scores):.2f}")
    else:
        print("No valid scores retrieved.")

if __name__ == "__main__":
    main()
