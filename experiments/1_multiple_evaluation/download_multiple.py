import os, datasets

# Dataset revision for reproducibility. 
REVISION="ad8bf4eef3585b16cd5738d736fc5cff7b0f938a"

output_dir = 'benchmarks'
if not os.path.exists(output_dir): os.makedirs(output_dir, exist_ok=True)

languages = ["java", "jl", "lua", "r", "rkt", "hs"]
benchmarks = ["humaneval", "mbpp"]

for lang in languages:
    for benchmark in benchmarks:
        print(f'Fetching {lang} ({benchmark}) dataset...')
        dataset = datasets.load_dataset('nuprl/MultiPL-E', f'{benchmark}-{lang}', split='test', trust_remote_code=True, revision=REVISION)
        df = dataset.to_pandas()
        filepath = os.path.join(output_dir, f'{benchmark}-{lang}.jsonl')
        df.to_json(filepath, orient='records', lines=True)

print('Datasets fetched and saved successfully.')