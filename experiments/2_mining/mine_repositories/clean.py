
import os, argparse, pandas as pd

def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """

    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--clean_file', 
                        action='store_true',
                        help='True if a file is be cleaned, False otherwise')
    parser.add_argument('--filter_by_creation_date', 
                        action='store_true',
                        help='Filter repositories by creation date (after 2024-03-05)')
    
    required = parser.add_argument_group('required arguments')
    required.add_argument('--input_files', '-i',
                        metavar='NAMES',
                        dest='files',
                        required=True,
                        nargs='+',
                        help='List of the files containing the data to be cleaned')
                        
    
    return parser

if __name__ == '__main__':  
    parser = get_argparser()
    args = parser.parse_args()

    for file in args.files:
        if not os.path.exists(file):
            raise FileNotFoundError(f"File {file} does not exist.")

        df = pd.read_json(file, orient='records')

        if args.filter_by_creation_date:
            print(f"Filtering repositories by creation date in {file}\n\
                  Number of repositories before filtering: {df.shape[0]}")
            
            df['creation_date_clean'] = df['creation_date'].astype(str).str.replace(r'\s+[A-Z]{3,}$', '', regex=True)
            df['creation_date_parsed'] = pd.to_datetime(df['creation_date_clean'], errors='coerce')

            if 'gleam' in file.lower():
                print("Filtering Gleam repositories created after 2024-03-05")
                df = df[df['creation_date_parsed'] > pd.Timestamp('2024-03-05')]
            elif 'moonbit' in file.lower():
                print("Filtering Moonbit repositories created after 2025-01-01")
                df = df[df['creation_date_parsed'] > pd.Timestamp('2025-01-01')]

            df.drop(columns=['creation_date_clean', 'creation_date_parsed'], inplace=True)
            print(f"Number of repositories after filtering: {df.shape[0]}")

            if args.clean_file:
                cleaned_file = file.replace('.json', '_cleaned.json')
                df.to_json(cleaned_file, orient='records', indent=4)

        if not args.clean_file:
            print(f"Filtering repositories without a valid docstring in {file}\n\
                  Number of repositories before filtering: {df.shape[0]}")
            
            df['valid_docstring'] = (
                df['docstring'].notna() & 
                df['docstring'].apply(lambda x: isinstance(x, str) and len(x) >= 10 and x.isascii())
            )

            df_with_docstring = df[df['valid_docstring']].copy()
            print(f"Number of valid docstrings: {df_with_docstring.shape[0]}")

            cleaned_file = file.replace('.json', '_cleaned.json')
            df_with_docstring.to_json(cleaned_file, orient='records')