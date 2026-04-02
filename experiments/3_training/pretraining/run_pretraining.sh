#!/bin/bash

MODEL_NAME="Qwen/Qwen2.5-Coder-32B"
LANGUAGE="gleam"

python3 -u pretrain.py \
    --model_name $MODEL_NAME \
    --training_data ./data/${LANGUAGE}_pretraining_files.jsonl \
    --documentation_path "${LANGUAGE}_docs" \
    --max_model_length 2048  \
    --output_dir "${LANGUAGE}_pretrained_checkpoints"  \