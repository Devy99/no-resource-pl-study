import os, pandas as pd


def get_info_from_path(path):
    parts = path.split(os.sep)

    model = parts[3]
    language = parts[4]
    benchmark = parts[5]
    technique = parts[2]
    
    return model, language, benchmark, technique


def main():
    folder_path = "./treatments"
    output = "code_generation_results.csv"

    csv_file = open(output, "w")
    csv_file.write("model,language,benchmark,technique,problem,passed\n")

    for root, _, files in os.walk(folder_path):
        for file in files:
            if 'results.jsonl' in file:
                print(f"Processing file: {file}")
                model, language, benchmark, technique = get_info_from_path(root)

                df = pd.read_json(os.path.join(root, file), lines=True)
                for _, row in df.iterrows():
                    task_id = row['name'] if 'name' in row else row['task_id']
                    passes = row['passes']
                    for result in passes:
                        csv_file.write(f"{model},{language},{benchmark},{technique},{task_id},{1 if result else 0}\n")

if __name__ == "__main__":
    main()