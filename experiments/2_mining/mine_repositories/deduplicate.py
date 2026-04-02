from parsers.gleam_parser import GleamParser
from parsers.moonbit_parser import MoonBitParser
import os, argparse, pandas as pd

def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """
    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--input_files', '-f',
                        metavar='PATH',
                        dest='input_files',
                        required=False,
                        default=None,
                        help='Path to the files to be cleaned')
    parser.add_argument('--deduplicated_path', '-p',
                        metavar='PATH',
                        dest='deduplicated_path',
                        type=str,
                        default='./deduplicated',
                        required=False,
                        help='Path to save the deduplicated files')
                        

    required = parser.add_argument_group('required arguments')
    required.add_argument('--functions_file', '-i',
                        metavar='NAMES',
                        dest='file',
                        required=True,
                        help='File containing the data to be cleaned')
    required.add_argument('--lang', '-l',
                        metavar='LANGUAGE',
                        dest='lang',
                        required=True,
                        help='Language of the data to be cleaned')
    
    return parser


def benchmark_functions():
    total_names = set()
    files = os.listdir('./benchmarks')

    for file in files:
        df = pd.read_json(f'./benchmarks/{file}', lines=True)

        if 'mceval' in file:
            df['entrypoint'] = df['entry_point']
        else:
            df['entrypoint'] = df['name'].apply(lambda x: '_'.join(x.split('_')[2:]))
            
        func_names = df['entrypoint'].tolist()
        func_names = [name.replace('_', '')
                          .replace('-', '')
                          .replace('?', '')
                          .lower() for name in func_names]

        total_names.update(func_names)
    
    print(f"Total benchmarks function names: {len(total_names)}")
    return total_names

def is_body_empty(body: str) -> bool:
    """
    Check if the body implementation is empty
    """

    no_brackets_body = body.replace('{', '').replace('}', '')
    body_lines = no_brackets_body.strip().split('\n')

    no_comment_lines = list()
    for line in body_lines:
        line = line.strip()
        if line.startswith('//') or line.startswith('///'):
            continue

        no_comment_lines.append(line)
    
    cleaned_body = '\n'.join(no_comment_lines)

    if not cleaned_body.strip():
        return True
    
    return False

def is_todo(code: str, lang: str) -> bool:
    """
    Check if the body implementation contains a TODO comment or is not implemented
    """
    if 'TODO' in code:
        return True
    
    if lang == 'gleam' and 'todo' in code:
            return True
    
    if lang == 'moonbit' and '...' in code:
            return True
    
    return False
    
if __name__ == "__main__":
    parser = get_argparser()
    args = parser.parse_args()

    func_names = benchmark_functions()
    file = args.file
    if not os.path.exists(file):
        raise FileNotFoundError(f"File {file} does not exist.")
    
    df = pd.read_json(file, orient='records')
    initial_length = len(df)

    lang = args.lang
    if lang == 'gleam':
        parser = GleamParser()
    elif lang == 'moonbit':
        parser = MoonBitParser()

    if args.input_files:
        files_df = pd.read_json(args.input_files)
        total_files = len(files_df)
    
    deduplicated_funcs = list()
    for idx, row in df.iterrows():
        code = row['code']
        file_id, repository = row['file_id'], row['repository']
        parser.code = code
        result = parser.parse("function")
        name, body = result["name"], result["body"]

        if not name or not body:
            print(f"Function name or body is empty. Removing {code} from {repository}.")
            continue

        normalized_name = name.replace('_', '').replace('-', '').replace('?', '').lower()
        if normalized_name in func_names:
            if args.input_files:
                assert len(files_df[(files_df['file_id'] == file_id) & (files_df['repository'] == repository)]) <= 1, \
                    f"Multiple files with the same file_id {file_id} and repository {repository} found in the input files."

                files_df = files_df[~((files_df['file_id'] == file_id) & (files_df['repository'] == repository))]
                print(f"Removed file {file_id} from {repository} as it is in the benchmark dataset.")

            print(f"Function name {name} is in the benchmark dataset. Removing it from {repository}.")
            continue

        if is_todo(body, lang):
            print(f"Function {name} is a TODO. Removing it.")
            continue
    
        if is_body_empty(body):
            print(f"Function {name} is empty. Removing it.")
            continue

        row['name'] = name
        row['body'] = body
        deduplicated_funcs.append(row)
    
    print(f"Initial number of functions: {initial_length}")
    print(f"Total deduplicated functions: {len(deduplicated_funcs)}")

    deduplicated_df = pd.DataFrame(deduplicated_funcs)
    deduplicated_df = deduplicated_df.drop_duplicates(subset=['code'])
    print(f"Total deduplicated functions after removing internal duplicates: {len(deduplicated_df)}")

    deduplicated_df.to_json(file.replace('.json', '_deduplicated.json'), orient='records', lines=True)


    if args.input_files:
        print(f"Initial number of files: {total_files}")
        print(f"Total files after deduplication: {len(files_df)}")

        files_df = files_df.drop_duplicates(subset=['code'])
        files_df.to_json(args.input_files.replace('.json', '_deduplicated.json'), orient='records', lines=True)
        print(f"Total files after removing duplicates: {len(files_df)}")