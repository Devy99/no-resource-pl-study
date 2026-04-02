#!/bin/bash

python3 -u diff.py \
    --base_model_path Qwen/Qwen2.5-Coder-32B \
    --instruct_model_path Qwen/Qwen2.5-Coder-32B-Instruct \
    --finetuned_model_path /path/to/pretrained/model \
    --checkpoint_diff_output_path /path/to/output/checkpoint \
    --is_peft True 