import os, json, gzip, argparse


def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """

    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--output_dir', '-o',
                        metavar='PATH',
                        dest='output_dir',
                        required=False,
                        default='output',
                        help='Path to the results directory')
    
    required = parser.add_argument_group('required arguments')
    required.add_argument('--input_dir', '-i',
                        metavar='PATH',
                        dest='input_dir',
                        required=True,
                        help='Path to the input files')
    required.add_argument('--language', '-l',
                        metavar='NAME',
                        dest='language',
                        required=True,
                        choices=["Java", "Python", "Julia", "Lua", "R", "Racket", "Haskell"],
                        help='Language of the benchmark. Possible values: Java, Python, Julia, Lua, R, Racket, Haskell')
    return parser


def normalize_json(input_dir: str, language: str):
    """
    Normalize the JSON files in the input directory and save them to the output directory.
    """
    for root, _, files in os.walk(input_dir):
        for file in files:
            if file.endswith('.json.gz'):
                input_path = os.path.join(root, file)

                with gzip.open(input_path, 'rt', encoding='utf-8') as f_in:
                    data = json.load(f_in)

                    data['original_prompt'] = data['prompt']
                    data['prompt'] = '' # Clear the prompt since the output contains the full code
                    if language == 'Java':
                        for i in range(len(data['completions'])):
                            if 'class Problem' not in data['completions'][i]:
                                data['completions'][i] = 'import java.util.*;\nimport java.lang.reflect.*;\nimport org.javatuples.*;\nimport java.security.*;\nimport java.math.*;\nimport java.io.*;\nimport java.util.stream.*;\nclass Problem {\n' + data['completions'][i]
                        
                            # Remove last two brackets to make it compatible with MultiPL-E
                            data['completions'][i] = data['completions'][i].strip()[:-1].strip()[:-1]

                with gzip.open(input_path, 'wt', encoding='utf-8') as f_out:
                    json.dump(data, f_out)

if __name__ == '__main__':
    parser = get_argparser()
    args = parser.parse_args()

    normalize_json(args.input_dir, args.language)
    print(f'Normalized JSON files saved in {args.input_dir}')


