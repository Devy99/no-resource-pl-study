#!/bin/bash

MODEL_NAME="hosted_vllm/Qwen/Qwen2.5-Coder-32B-Instruct"

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

ITERATIONS=10
TEMPERATURE=0.2
MAX_TOKENS=4096
API_BASE="http://localhost:8000/v1"

AVAILABLE_LANGUAGES=("Python" "Java" "Julia" "Lua" "R" "Racket" "Haskell")
for LANGUAGE in "${AVAILABLE_LANGUAGES[@]}"; do
    echo "Running evaluation for language: $LANGUAGE"

    python3 -u pipeline.py \
        --model $MODEL_NAME \
        --language $LANGUAGE \
        --iterations $ITERATIONS \
        --output_dir $OUTPUT_DIR \
        --temperature $TEMPERATURE \
        --max_tokens $MAX_TOKENS \
        --api_base $API_BASE 
done