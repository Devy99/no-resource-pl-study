from typing import Optional, Literal
from litellm import completion
from collections import defaultdict
from utils import evaluator_factory, print_messages, estimator

import os, re, fire, pandas as pd, numpy as np

def parse_code_block(string: str, language: str) -> str:
    code_pattern = fr"```{language.lower()}\n(.*?)\n```"
    match = re.search(code_pattern, string, re.DOTALL)
    if match: return match.group(1)

    generic_code_pattern = r"```\n(.*?)\n```"
    match = re.search(generic_code_pattern, string, re.DOTALL)
    if match: return match.group(1)

    if "```" in string:
        return string.split("```")[1]
    else:
        return string

def generate(messages: list[dict], language, **args) -> str:
    response = completion(
        messages=messages,
        **args, seed=42,
        caching=False, cache={"no-cache": True, "no-store": True}
    )

    result = response.choices[0].message.content
    return parse_code_block(result, language)

def export_jsonl(row, output_file):
    with open(output_file, 'a') as f:
        f.write(row.to_json() + '\n')

def main(
    model: str,
    language: Literal['Python', 'Java', 'Julia', 'Lua', 'R', 'Racket', 'Haskell', 'Gleam', 'MoonBit'],
    iterations: Optional[int] = 1,
    output_dir: Optional[str] = 'output',
    verbose: Optional[bool] = True,
    timeout: Optional[int] = 60,
    **kwargs
): 
    """
    Args:
        model: Model name (compatible with LiteLLM format).
        language: Programming language. One of: Python, Java, Julia, Lua, R, Racket, Haskell, Gleam, MoonBit.
        iterations: Number of iterations to run for each code generation task.
        output_dir: Output directory.
        verbose: Whether to print completion messages.
        timeout: Timeout for code execution in seconds.
        **kwargs: Additional arguments used by LiteLLM for code generation, such as temperature, max_tokens, etc.
    """

    kwargs["model"] = model
    supported_languages = ['Python', 'Java', 'Julia', 'Lua', 'R', 'Racket', 'Haskell', 'Gleam', 'MoonBit']
    if language not in supported_languages:
        raise ValueError(f"Invalid language: {language}. Must be one of {supported_languages}")

    print("===== Main Arguments =====")
    print(f"Language: {language}")
    print(f"N. iterations: {iterations}")
    print(f"Output dir: {output_dir}")
    print(f"Verbose: {verbose}")
    print(f"Timeout: {timeout}")

    print("===== LiteLLM Arguments =====")
    for key, value in kwargs.items():
        print(f"{key}: {value}")

    os.makedirs(output_dir, exist_ok=True)
    benchmarks_dir, benchmark = 'benchmarks', 'mceval_hard'
    benchmark_path = os.path.join(benchmarks_dir, f"{benchmark}_{language.lower()}.jsonl")

    benchmark_df = pd.read_json(benchmark_path, lines=True)
    print(f"Loaded {benchmark} benchmark for {language} language")

    # Prompt adapted from Reflexion paper: https://github.com/noahshinn/reflexion
    system_prompt = f"""You are an AI that only responds with {language} code, NOT ENGLISH. You will be given a function signature and its docstring by the user. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```"""
    evaluator = evaluator_factory(language)

    results_dict = defaultdict(list)
    for i in range(iterations):
        print(f"### Running iteration {i+1}/{iterations} ")
        passed, num_instances = 0, len(benchmark_df)

        model_name_extracted = model.split("/")[-1].replace("-", "_")
        iteration_dir = os.path.join(output_dir, model_name_extracted, f"{benchmark}_{language.lower()}", f"iter_{i+1}")
        os.makedirs(iteration_dir, exist_ok=True)

        iter_df = benchmark_df.copy()
        results_filepath = os.path.join(iteration_dir, "result.jsonl")
        if os.path.exists(results_filepath):
            existing_results = pd.read_json(results_filepath, lines=True)
            passed = existing_results['passed'].sum()
            accuracy_evaluated = (existing_results['passed'].sum() / num_instances) * 100

            # Update results_dict for passk estimation
            for cnt, res_row in existing_results.iterrows():
                results_dict[cnt].append(1 if res_row['passed'] else 0)

            if len(existing_results) == num_instances:
                print(f"Interation {i+1} already completed with {accuracy_evaluated:.2f}% accuracy. Skipping...")
                continue
            else:
                benchmark_task_ids, existing_task_ids = benchmark_df['task_id'].tolist(), existing_results['task_id'].tolist()
                missing_task_ids = set(benchmark_task_ids) - set(existing_task_ids)
                iter_df = benchmark_df[benchmark_df['task_id'].isin(missing_task_ids)]
                print(f"Resuming evaluation for iteration {i+1}: {len(existing_results)} instances already evaluated.")

        for idx, row in iter_df.iterrows():
            prompt, tests = row.translated_prompt, row.translated_tests
            messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]

            solution = generate(messages, language, **kwargs)
            if verbose: 
                messages.append({"role": "assistant", "content": solution})
                print_messages(messages)

            status, output = evaluator.evaluate(solution, tests, timeout=timeout)

            if status == True: passed += 1
            print(f"Prompt {idx+1}/{num_instances} - Current accuracy: {(passed/(idx+1))*100:.2f}% ({passed}/{idx+1})")

            row['completion'] = solution
            row['test_output'] = output
            row['passed'] = status
            row['language'] = language
            results_dict[idx].append(1 if status else 0)

            results_filepath = os.path.join(iteration_dir, "result.jsonl")
            export_jsonl(row, results_filepath)
    
    for key in results_dict.keys():
        assert len(results_dict[key]) == iterations, f"Key {key} has {len(results_dict[key])} results, expected {iterations}"

    k = 1
    pass_k = np.mean([estimator(n=len(results_dict[key]), c=sum(results_dict[key]), k=k) for key in results_dict.keys()])
    print(f"Pass@{k} accuracy after {iterations} iterations: {pass_k * 100:.2f}%")

if __name__ == '__main__':
    fire.Fire(main)