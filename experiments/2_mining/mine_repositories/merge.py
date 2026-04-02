import os, json, argparse

def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """

    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--output_dir', '-o',
                        metavar='NAME',
                        dest='output_dir',
                        default='output',
                        help='Directory to save the merged files')
    parser.add_argument('--label', '-l',
                        metavar='NAME',
                        dest='label',
                        default=None,
                        help='Label to use for the merged files')
                        
    required = parser.add_argument_group('required arguments')
    required.add_argument('--input_dirs', '-i',
                        metavar='NAMES',
                        dest='directories',
                        required=True,
                        nargs='+',
                        help='List of the directories containing the files to merge')
    
    return parser

if __name__ == '__main__':  
    parser = get_argparser()
    args = parser.parse_args()

    for directory in args.directories:
        print(f'Processing directory: {directory}')
        if not os.path.exists(directory):
            raise Exception(f'The directory {directory} does not exist')
        
        print(f'Merging files from {directory} ...')
        
        dir_data = list()
        for file in os.listdir(directory):
            if file.endswith('.json'):
                with open(f'{directory}/{file}', 'r') as f:
                    dir_data.extend(json.load(f))
        
        dir_name = directory.split('/')[-1]

        output_dir = args.output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        label = args.label if args.label else dir_name
        output_filename = f'{output_dir}/{label}.json'
        with open(output_filename, 'w') as f:
            json.dump(dir_data, f, indent=4)

