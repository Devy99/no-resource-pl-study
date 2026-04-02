#!/bin/bash

python3 preprocess.py --input_file ./data/gleam_raw.jsonl --output_file ./data/gleam_fine_tuning.jsonl
llamafactory-cli train gleam_train.yaml