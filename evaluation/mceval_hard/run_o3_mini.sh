#!/bin/bash

export OPENAI_API_KEY="your_api_key"

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

MODEL_NAME="o3-mini-2025-01-31"
ITERATIONS=10
MAX_TOKENS=32768

AVAILABLE_LANGUAGES=("Python" "Java" "Julia" "Lua" "R" "Racket" "Haskell")
for LANGUAGE in "${AVAILABLE_LANGUAGES[@]}"; do
    echo "Running evaluation for language: $LANGUAGE"

    python3 -u pipeline.py \
        --model $MODEL_NAME \
        --language $LANGUAGE \
        --iterations $ITERATIONS \
        --output_dir $OUTPUT_DIR \
        --max_completion_tokens $MAX_TOKENS 

done
