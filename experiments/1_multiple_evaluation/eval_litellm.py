"""
Script adapted from https://github.com/nuprl/MultiPL-E
"""
from typing import List, Tuple
from litellm import completion
from multipl_e.completions import partial_arg_parser, make_main

import re

global model
global language_label
global is_reasoning_model

def parse_code_block(string: str) -> str:
    global language_label

    markdown_label = language_label.lower()
    code_pattern = fr"```{markdown_label}\n(.*?)\n```"
    match = re.search(code_pattern, string, re.DOTALL)
    if match: return match.group(1)

    generic_code_pattern = r"```\n(.*?)\n```"
    match = re.search(generic_code_pattern, string, re.DOTALL)
    if match: return match.group(1)

    if "```" in string:
        return string.split("```")[1]
    else:
        return string

def generate(system_prompt: str, prompt: str, **args) -> Tuple[str, object]:
    response = completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        **args, seed=42,
        caching=False, cache={"no-cache": True, "no-store": True}
    )

    result = response.choices[0].message.content
    return parse_code_block(result)

def completions(prompts: List[str], max_tokens: int, temperature: float, top_p, stop) -> List[str]:
    global model, language_label, is_reasoning_model

    # Prompt adapted from Reflexion paper: https://github.com/noahshinn/reflexion
    system_prompt = f"""You are an AI that only responds with {language_label} code, NOT ENGLISH. You will be given a function signature and its docstring by the user. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```"""
    
    results = list()
    for prompt in prompts:
        kwargs = {"model": model}
        kwargs["max_completion_tokens" if is_reasoning_model else "max_tokens"] = max_tokens
        if not is_reasoning_model:
            kwargs["top_p"] = top_p
            kwargs["temperature"] = temperature
        if 'vllm' in model:
            kwargs["api_base"] = "http://localhost:8000/v1"

        result = ''
        try:                
            result = generate(system_prompt, prompt, **kwargs)
        except Exception as e:
            print("Exception:", e)
        
        results.append(result)
    return results


def main():
    global model
    global language_label
    global is_reasoning_model

    args = partial_arg_parser()
    args.add_argument("--model", type=str)
    args.add_argument("--is-reasoning-model", type=str, choices=["True", "False"])
    args.add_argument("--language-label", type=str)
    args = args.parse_args()

    print("Arguments:")
    for arg in vars(args):
        print(f"{arg}: {getattr(args, arg)}")

    model = args.model
    language_label = args.language_label
    is_reasoning_model = True if args.is_reasoning_model == "True" else False
    name = model.replace("/", "_")

    make_main(args, name, completions)

if __name__ == "__main__":
    main()
