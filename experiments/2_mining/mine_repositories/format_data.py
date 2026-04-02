import os, pandas as pd

if __name__ == "__main__":

    output_dir = "final_results"
    os.makedirs(output_dir, exist_ok=True)

    # Store the pre-training dataset
    pre_training_dir = os.path.join(output_dir, "pre_training")
    os.makedirs(pre_training_dir, exist_ok=True)

    results_dir = "results"
    moonbit_cleaned_files = os.path.join(results_dir, "moonbit_files_cleaned_deduplicated.json")
    pre_training_moon_df = pd.read_json(moonbit_cleaned_files, lines=True)
    output_filepath = os.path.join(pre_training_dir, "moonbit_pretraining_files.jsonl")
    pre_training_moon_df.to_json(output_filepath, orient="records", lines=True)
    print("Pre-training Moonbit files saved to", output_filepath)

    gleam_cleaned_files = os.path.join(results_dir, "gleam_files_cleaned_deduplicated.json")
    pre_training_gleam_df = pd.read_json(gleam_cleaned_files, lines=True)
    output_filepath = os.path.join(pre_training_dir, "gleam_pretraining_files.jsonl")
    pre_training_gleam_df.to_json(output_filepath, orient="records", lines=True)
    print("Pre-training Gleam files saved to", output_filepath)

    # Store the knowledge-base dataset for few-shot learning
    few_shot_dir = os.path.join(output_dir, "few_shot")
    os.makedirs(few_shot_dir, exist_ok=True)

    moonbit_few_shot_funcs = os.path.join(results_dir, "data_moonbit_cleaned_deduplicated.json")

    formatted_moonbit_rows = list()
    few_shot_moon_df = pd.read_json(moonbit_few_shot_funcs, lines=True)
    for idx, row in few_shot_moon_df.iterrows():
        code = row['code']
        docstring = row['docstring']
        body = row['body']

        assert body.strip()[0] == "{", "Body should start with '{' character"
        signature = code.replace(body, "{")
        row['prompt'] = f"{docstring}\n{signature}"
        row['implementation'] = f"{docstring}\n{code}"
        formatted_moonbit_rows.append(row)
    
    fewshot_moon_formatted_df = pd.DataFrame(formatted_moonbit_rows)
    fewshot_moon_formatted_df = fewshot_moon_formatted_df[['prompt', 'implementation', 'docstring', 'repository', 'creation_date', 'language', 'name']]

    output_filepath = os.path.join(few_shot_dir, "moonbit_few_shot_functions.jsonl")
    fewshot_moon_formatted_df.to_json(output_filepath, orient="records", lines=True)
    print("Few-shot Moonbit functions saved to", output_filepath)

    gleam_libraries = "import birl\nimport birl/duration\nimport birl/interval\nimport gleam/bit_array\nimport gleam/bool\nimport gleam/bytes_tree\nimport gleam/dict\nimport gleam/dynamic\nimport gleam/dynamic/decode\nimport gleam/float\nimport gleam/function\nimport gleam/int\nimport gleam/io\nimport gleam/list\nimport gleam/option\nimport gleam/order\nimport gleam/pair\nimport gleam/result\nimport gleam/set\nimport gleam/string\nimport gleam/string_tree\nimport gleam/uri\n\n"
    gleam_few_shot_funcs = os.path.join(results_dir, "data_gleam_cleaned_deduplicated.json")
    formatted_gleam_rows = list()
    few_shot_gleam_df = pd.read_json(gleam_few_shot_funcs, lines=True)
    for idx, row in few_shot_gleam_df.iterrows():
        code = row['code']
        docstring = row['docstring']
        body = row['body']

        assert body.strip()[0] == "{", "Body should start with '{' character"
        signature = code.replace(body, "{")
        row['prompt'] = f"{gleam_libraries}{docstring}\n{signature}"
        row['implementation'] = f"{gleam_libraries}{docstring}\n{code}"
        formatted_gleam_rows.append(row)

    fewshot_gleam_formatted_df = pd.DataFrame(formatted_gleam_rows)
    fewshot_gleam_formatted_df = fewshot_gleam_formatted_df[['prompt', 'implementation', 'docstring', 'repository', 'creation_date', 'language', 'name']]

    output_filepath = os.path.join(few_shot_dir, "gleam_few_shot_functions.jsonl")
    fewshot_gleam_formatted_df.to_json(output_filepath, orient="records", lines=True)
    print("Few-shot Gleam functions saved to", output_filepath)

    # Prepare fine-tuning dataset
    fine_tuning_dir = os.path.join(output_dir, "fine_tuning")
    os.makedirs(fine_tuning_dir, exist_ok=True)

    system_prompt = """You are an AI that only responds with {language} code, NOT ENGLISH. You will be given a function signature and its docstring by the user. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```"""
    moonbit_system_prompt = system_prompt.format(language="MoonBit")

    formatted_moonbit_finetuning_rows = list()
    for idx, row in fewshot_moon_formatted_df.iterrows():
        prompt = row['prompt']
        implementation = row['implementation']
        row = {
            "messages":[
                {"role": "system", "content": moonbit_system_prompt},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": f"```\n{implementation}\n```"}
            ],
            "format": "chatml"
        }

        formatted_moonbit_finetuning_rows.append(row)
    
    moonbit_finetuning_df = pd.DataFrame(formatted_moonbit_finetuning_rows)
    output_filepath = os.path.join(fine_tuning_dir, "moonbit_fine_tuning.jsonl")
    moonbit_finetuning_df.to_json(output_filepath, orient="records", lines=True)
    print("Fine-tuning Moonbit dataset saved to", output_filepath)


    gleam_system_prompt = system_prompt.format(language="Gleam")
    formatted_gleam_finetuning_rows = list()
    for idx, row in fewshot_gleam_formatted_df.iterrows():
        prompt = row['prompt']
        implementation = row['implementation']

        row = {
            "messages":[
                {"role": "system", "content": gleam_system_prompt},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": f"```\n{implementation}\n```"}
            ],
            "format": "chatml"
        }

        formatted_gleam_finetuning_rows.append(row)
        
    gleam_finetuning_df = pd.DataFrame(formatted_gleam_finetuning_rows)
    output_filepath = os.path.join(fine_tuning_dir, "gleam_fine_tuning.jsonl")
    gleam_finetuning_df.to_json(output_filepath, orient="records", lines=True)
    print("Fine-tuning Gleam dataset saved to", output_filepath)

    print("All datasets have been formatted and saved successfully.")