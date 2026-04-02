#!/bin/bash

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

# Merge mined repositories and separate functions with valid docstring (for the knowledge base)
python3 -u merge.py --input_dirs data_gleam data_moonbit --output_dir $OUTPUT_DIR
python3 -u merge.py --input_dirs ./data_gleam/files --output_dir $OUTPUT_DIR --label gleam_files
python3 -u merge.py --input_dirs ./data_moonbit/files --output_dir $OUTPUT_DIR --label moonbit_files

python3 -u clean.py --input_files ./$OUTPUT_DIR/data_gleam.json --filter_by_creation_date
python3 -u clean.py --input_files ./$OUTPUT_DIR/gleam_files.json --filter_by_creation_date --clean_file
python3 -u clean.py --input_files  ./$OUTPUT_DIR/data_moonbit.json --filter_by_creation_date
python3 -u clean.py --input_files  ./$OUTPUT_DIR/moonbit_files.json --filter_by_creation_date --clean_file

# Deduplicate functions / files
echo "Deduplicating Gleam functions ..."
python3 -u deduplicate.py --functions_file ./$OUTPUT_DIR/data_gleam_cleaned.json --lang gleam
python3 -u deduplicate.py --functions_file ./$OUTPUT_DIR/data_gleam.json --input_files ./$OUTPUT_DIR/gleam_files_cleaned.json --lang gleam

echo "Deduplicating MoonBit functions ..."
python3 -u deduplicate.py --functions_file ./$OUTPUT_DIR/data_moonbit_cleaned.json --lang moonbit
python3 -u deduplicate.py --functions_file ./$OUTPUT_DIR/data_moonbit.json --input_files ./$OUTPUT_DIR/moonbit_files_cleaned.json --lang moonbit

# Format the cleaned files for pre-training, fine-tuning, and fewshot
python3 format_data.py