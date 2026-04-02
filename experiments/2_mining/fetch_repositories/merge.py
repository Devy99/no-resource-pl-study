import os, argparse, pandas as pd

def get_argparser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--output_directory', type=str, default='out_requests', help='Directory to save the output files ')

    required = parser.add_argument_group('required arguments')
    required.add_argument('--language', type=str, choices=['gleam', 'moonbit'], required=True, help='Programming language to merge and clean')
    required.add_argument('--req_dir', type=str, required=True, help='Directory containing the files to merge')
    return parser

if __name__ == "__main__":
    parser = get_argparser()
    args = parser.parse_args()

    language = args.language
    github_repo_filepath = f"{args.req_dir}/{args.language}_github_requests.json"
    github_repositories = pd.read_json(github_repo_filepath)
    print(f"Number of repositories fetched from GitHub: {len(github_repositories)}")

    # Remove duplicates and forks
    github_repositories = github_repositories.drop_duplicates(subset='full_name')
    github_repositories = github_repositories[github_repositories['fork'] == False]
    print(f"Number of unique repositories after cleaning: {len(github_repositories)}")

    github_repositories['full_name'] = github_repositories['full_name'].str.replace('/', '_')

    if language == 'gleam':
        # Remove repositories before the first stable release
        github_repositories['created_at'] = pd.to_datetime(github_repositories['created_at'], utc=True)
        github_repositories = github_repositories[github_repositories['created_at'] > pd.Timestamp('2024-03-05', tz='UTC')]
        print(f"Number of repositories after filtering by creation date: {len(github_repositories)}")
    
    os.makedirs(args.output_directory, exist_ok=True)
    github_repositories = github_repositories[['id', 'full_name', 'html_url', 'created_at', 'language']]
    github_repositories['created_at'] = github_repositories['created_at'].dt.strftime('%Y-%m-%d')
    github_repositories.to_json(f"{args.output_directory}/{language}_github_repositories.jsonl", orient='records', lines=True)

    output_filepath = f"{args.output_directory}/{language}_repos.txt"
    with open(output_filepath, 'w') as f:
        for url in github_repositories['html_url']:
            f.write(url + '\n')