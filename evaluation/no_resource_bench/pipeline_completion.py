from typing import Optional, Literal
from litellm import text_completion
from collections import defaultdict
from parsers.gleam_parser import GleamParser
from parsers.moonbit_parser import MoonBitParser
from utils import evaluator_factory, strategy_factory, print_messages, postprocess_completion, estimator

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

def generate(prompt, language, **args) -> str:
    stop_tokens = []
    if language == 'MoonBit':
        stop_tokens = ['\n\n// ', 'fn main', '\n\nprint']
    elif language == 'Gleam':
        stop_tokens = ['\n\n// ', 'fn main', '\n\nio.print', 'pub fn']

    response = text_completion(
        prompt=prompt,
        **args, seed=42,
        caching=False, cache={"no-cache": True, "no-store": True},
        stop=stop_tokens
    )

    result = prompt + response.choices[0].text
    return result

def export_jsonl(row, output_file):
    with open(output_file, 'a') as f:
        f.write(row.to_json() + '\n')

def main(
    model: str,
    language: Literal['Gleam', 'MoonBit'],
    benchmark: Literal['mceval_hard', 'humaneval', 'mbpp'],
    strategy_name: Optional[Literal['zeroshot', 'fewshot', 'rag']] = 'zeroshot',
    override_cache: Optional[bool] = False,
    remove_thinking: Optional[bool] = False,
    run_single_tests: Optional[bool] = False,
    iterations: Optional[int] = 1,
    output_dir: Optional[str] = 'output',
    verbose: Optional[bool] = True,
    timeout: Optional[int] = 60,
    **kwargs
): 
    """
    Args:
        model: Model name (compatible with LiteLLM format).
        language: Programming language. One of Gleam and MoonBit.
        benchmark: Benchmark to use. One of 'mceval_hard', 'humaneval', 'mbpp'.
        strategy_name: Strategy to use for code generation. One of 'zeroshot', 'fewshot', 'rag'.
        override_cache: Whether to override the cache for the strategy.
        remove_thinking: Whether to remove the thinking part from the generated code.
        iterations: Number of iterations to run for each code generation task.
        output_dir: Output directory.
        verbose: Whether to print completion messages.
        timeout: Timeout for code execution in seconds.
        **kwargs: Additional arguments used by LiteLLM for code generation, such as temperature, max_tokens, etc.
    """

    kwargs["model"] = model
    supported_languages = ['Gleam', 'MoonBit']
    if language not in supported_languages:
        raise ValueError(f"Invalid language: {language}. Must be one of {supported_languages}")
    
    supported_benchmarks = ['mceval_hard', 'humaneval', 'mbpp']
    if benchmark not in supported_benchmarks:
        raise ValueError(f"Invalid benchmark: {benchmark}. Must be one of {supported_benchmarks}")
    
    supported_strategies = ['zeroshot', 'fewshot', 'rag']
    if strategy_name not in supported_strategies:
        raise ValueError(f"Invalid strategy: {strategy_name}. Must be one of {supported_strategies}")

    print("===== Main Arguments =====")
    print(f"Language: {language}")
    print(f"Benchmark: {benchmark}")
    print(f"Strategy: {strategy_name}")
    print(f"N. iterations: {iterations}")
    print(f"Run single tests: {run_single_tests}")
    print(f"Output dir: {output_dir}")
    print(f"Verbose: {verbose}")
    print(f"Timeout: {timeout}")
    print(f"Override cache: {override_cache}")
    print(f"Remove thinking tokens: {remove_thinking}")

    print("===== LiteLLM Arguments =====")
    for key, value in kwargs.items():
        print(f"{key}: {value}")

    os.makedirs(output_dir, exist_ok=True)
    benchmarks_dir = 'benchmarks'
    benchmark_path = os.path.join(benchmarks_dir, f"{benchmark}_{language.lower()}.jsonl")

    benchmark_df = pd.read_json(benchmark_path, lines=True)
    print(f"Loaded {benchmark} benchmark for {language} language")

    # Prompt adapted from Reflexion paper: https://github.com/noahshinn/reflexion
    system_prompt = f"""You are an AI that only responds with {language} code, NOT ENGLISH. You will be given a function signature and its docstring by the user. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```"""

    evaluator = evaluator_factory(language)
    strategy = strategy_factory(strategy_name, language, override_cache=override_cache)
    parser = GleamParser() if language == 'Gleam' else MoonBitParser()

    strategy.system_prompt = system_prompt
    cache_label = f"{benchmark.lower()}_{language.lower()}"

    prompt_list = benchmark_df['translated_prompt'].tolist()
    messages_dict = strategy.generate_cache(prompt_list, cache_label, override_cache=override_cache)

    full_pass_dict, avg_pass_dict = defaultdict(list), defaultdict(list)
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

            avg_pass_evaluated = 0
            if run_single_tests:
                avg_pass_evaluated = existing_results['test_output'].apply(lambda outputs: np.mean([out['status'] for out in outputs])).mean() * 100

            # Update results_dict for passk estimation
            for cnt, res_row in existing_results.iterrows():
                full_pass_dict[cnt].append(1 if res_row['passed'] else 0)
                if run_single_tests:
                    avg_pass_dict[cnt].append(np.mean([out['status'] for out in res_row['test_output']]))

            if len(existing_results) == num_instances:
                print(f"Interation {i+1} already completed with {accuracy_evaluated:.2f}% accuracy and passed% of {avg_pass_evaluated:.2f}%. Skipping...")
                continue
            else:
                id_col = 'task_id' if 'task_id' in existing_results.columns else 'name'
                benchmark_task_ids, existing_task_ids = benchmark_df[id_col].tolist(), existing_results[id_col].tolist()
                missing_task_ids = set(benchmark_task_ids) - set(existing_task_ids)
                iter_df = benchmark_df[benchmark_df[id_col].isin(missing_task_ids)]
                print(f"Resuming evaluation for iteration {i+1}: {len(existing_results)} instances already evaluated.")

        for idx, row in iter_df.iterrows():
            prompt = row.translated_prompt
            messages = messages_dict[prompt]

            solution = generate(prompt, language, **kwargs)
            solution = postprocess_completion(parser, solution, benchmark)
            if verbose: 
                print_messages(messages + [{"role": "assistant", "content": solution}])

            tests = []
            all_passed = False
            if run_single_tests:
                utilities, tests = row['test_utilities'], row['single_test_cases']
                test_prefix = '\npub fn main() {\n' if language == "Gleam" else '\ntest {\n\t'
                test_suffix = '\n}'
                tests = [utilities + "\n" + test_prefix + test + test_suffix for test in tests]
            else:
                tests = [row.translated_tests]

            assert len(tests) > 0, "No tests found for this prompt."

            statuses, outputs = evaluator.evaluate(solution, tests, timeout=timeout)
            for cnt, out in enumerate(outputs):
                status = out['status']
                print(f"Test {cnt+1}/{len(tests)} - {'Passed' if status else 'Failed'}")
            
            if all(statuses): 
                all_passed = True
                passed += 1

            avg_passed = sum(statuses) / len(statuses)
            print(f"Prompt {idx+1}/{num_instances} - Passed%: {avg_passed*100:.2f}% \
                  - Current accuracy: {(passed/(idx+1))*100:.2f}% ({passed}/{idx+1})")

            row['completion'] = solution
            row['test_output'] = outputs
            row['passed'] = all_passed
            row['language'] = language
            row['context'] = []
            full_pass_dict[idx].append(1 if all_passed else 0)
            avg_pass_dict[idx].append(avg_passed)

            export_jsonl(row, results_filepath)

    for key in full_pass_dict.keys():
        assert len(full_pass_dict[key]) == iterations, f"Key {key} has {len(full_pass_dict[key])} results, expected {iterations}"

    k = 1
    pass_k = np.mean([estimator(n=len(full_pass_dict[key]), c=sum(full_pass_dict[key]), k=k) for key in full_pass_dict.keys()])
    print(f"Pass@{k} accuracy after {iterations} iterations: {pass_k * 100:.2f}%")
    if run_single_tests:
        avg_pass_rate = np.mean([np.mean(avg_pass_dict[key]) for key in avg_pass_dict.keys()])
        print(f"Passed% accuracy after {iterations} iterations: {avg_pass_rate * 100:.2f}%")

if __name__ == '__main__':
    fire.Fire(main)