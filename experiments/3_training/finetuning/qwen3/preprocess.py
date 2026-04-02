import os, argparse, pandas as pd

def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """
    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--output_file', '-o',
                    metavar='PATH',
                    dest='output_file',
                    required=False,
                    default='output.jsonl',
                    help='Path to the result file')
    
    required = parser.add_argument_group('required arguments')
    required.add_argument('--input_file', '-i',
                    metavar='PATH',
                    dest='input_file',
                    required=True,
                    help='Path to the input file containing the data to be processed')

    return parser


if __name__ == "__main__":
    parser = get_argparser()
    args = parser.parse_args()

    input_file = args.input_file
    output_file = args.output_file
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file {input_file} does not exist.")
    
    print(f"Processing data from {input_file} ...")
    
    df = pd.read_json(input_file, lines=True)
    df = df.drop(columns=['format'])

    # Update training dataset to /no_think instruction
    cleaned_rows = []
    for _, row in df.iterrows():
        messages = row['messages']
        assert len(messages) == 3, "Each row must contain exactly three messages."
        messages[0]['content'] =  messages[0]['content'] + ' /no_think'
        messages[2]['content'] = '<think>\n\n</think>\n\n' + messages[2]['content']
        cleaned_rows.append(row)

    df = pd.DataFrame(cleaned_rows)
    df.to_json(output_file, orient='records', lines=True)
    print(f"Processed data saved to {output_file}")
