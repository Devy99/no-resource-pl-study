#!/bin/bash

python3 preprocess.py --input_file ./data/moonbit_raw.jsonl --output_file ./data/moonbit_fine_tuning.jsonl
llamafactory-cli train moonbit_train.yaml