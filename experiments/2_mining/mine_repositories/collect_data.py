from parsers.gleam_parser import GleamParser
from parsers.moonbit_parser import MoonBitParser
from datetime import datetime
from git import Repo
import os, uuid, json, stat, pytz, shutil, argparse

def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """

    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--output_dir', '-o',
                        metavar='PATH',
                        dest='out_dir',
                        required=False,
                        type=str,
                        default='output',
                        help='Name of the directory where to save data for each repository')

    required = parser.add_argument_group('required arguments')
    required.add_argument('--repository', '-r',
                        metavar='NAME',
                        dest='repository',
                        required=True,
                        type=str,
                        help='Name of the repository to mine')
    required.add_argument('--language', '-l',
                        metavar='TYPE',
                        dest='language',
                        required=True,
                        type=str,
                        choices=['gleam', 'moonbit'],
                        help='Language of the files to retrieve from the repository')
    
    return parser

def clear_folder(path):
    for root, dirs, files in os.walk(path):
        for dir in dirs:
            os.chmod(os.path.join(root, dir), stat.S_IRWXU)
        for file in files:
            os.chmod(os.path.join(root, file), stat.S_IRWXU)

    return shutil.rmtree(path, ignore_errors=True)

def get_language_utils(language):
    """
    Get the parser and extension for the given language
    """
    if language == 'gleam':
        parser =  GleamParser()
    elif language == 'moonbit':
        parser = MoonBitParser()
    else:
        parser = None
    return parser, parser.extension

if __name__ == '__main__':  
    parser = get_argparser()
    args = parser.parse_args()

    print(f"Processing repository {args.repository} ...")
    repo_dir = "repos_clone_dir"
    if not os.path.exists(repo_dir): os.makedirs(repo_dir)
    clone_dir = os.path.join(repo_dir, args.repository.replace("/", "-"))
    repo_url = f"{args.repository}.git"
    repo_name = '-'.join(args.repository.split("/")[-2:])

    try:
        repo = Repo.clone_from(repo_url, clone_dir)
    except:
        print(f"Cannot mine the following repository: {args.repository}")
        exit(1)

    files = list()
    parser, extension = get_language_utils(args.language)
    for root, _, filenames in os.walk(clone_dir):
        for filename in filenames:
            if filename.endswith(f'.{extension}'):
                filepath = os.path.join(root, filename)
                files.append(filepath)

    repo_data, repo_files = list(), list()
    for cnt, file in enumerate(files):
        #print(f"Processing file {file} ...")
        relative_path = os.path.relpath(file, clone_dir)
        relative_path = relative_path.replace(' ','\ ')
        creation_date = os.popen(f"git --git-dir ./{clone_dir}/.git log --follow --format=%ad --date default -- {relative_path} | tail -1").read().strip()
        if not creation_date: continue

        creation_date = datetime.strptime(creation_date, "%a %b %d %H:%M:%S %Y %z")
        creation_date = creation_date.astimezone(pytz.timezone('Europe/Madrid'))
        creation_date = creation_date.strftime("%Y-%m-%d %H:%M:%S %Z")

        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
            code = f.read()
            repo_files.append({
                "file_id": cnt,
                "path": relative_path,
                "code": code,
                "creation_date": creation_date,
                "repository": args.repository
            })
        
        parser.code = code
        funcs = parser.parse()
        for func in funcs:
            data = {
                "file_id": cnt,
                "code": func['code'],
                "docstring": func['docstring'],
                "start_line": func['start_line'],
                "end_line": func['end_line'],
                "repository": args.repository,
                "path": relative_path,
                "creation_date": creation_date,
                "language": args.language
            }
            repo_data.append(data)

    print(f"Mined {len(repo_data)} files from the repository {args.repository}\n")

    filename = repo_name
    out_file = os.path.join(args.out_dir, f"{filename}.json")
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(repo_data, f, indent=4)

    os.makedirs(os.path.join(args.out_dir, "files"), exist_ok=True)
    files_data_path = os.path.join(args.out_dir, "files", f"{filename}.json")
    with open(files_data_path, 'w', encoding='utf-8') as f:
        json.dump(repo_files, f, indent=4)

    try:
        clear_folder(clone_dir)
    except:
        random_str = str(uuid.uuid4())
        dir_name = os.path.basename(clone_dir)
        new_dir = f"{dir_name}-{random_str}"
        
        parent_dir = os.path.dirname(clone_dir)
        new_dir_path = os.path.join(parent_dir, new_dir)
        os.rename(clone_dir, new_dir_path)
