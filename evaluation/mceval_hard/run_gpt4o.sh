#!/bin/bash

export OPENAI_API_KEY="your_api_key"

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

MODEL_NAME="gpt-4o-2024-11-20"
ITERATIONS=10
TEMPERATURE=0.2
MAX_TOKENS=4096

AVAILABLE_LANGUAGES=("Python" "Java" "Julia" "Lua" "R" "Racket" "Haskell")
for LANGUAGE in "${AVAILABLE_LANGUAGES[@]}"; do
    echo "Running evaluation for language: $LANGUAGE"

python3 -u pipeline.py \
    --model $MODEL_NAME \
    --language $LANGUAGE \
    --iterations $ITERATIONS \
    --output_dir $OUTPUT_DIR \
    --temperature $TEMPERATURE \
    --max_tokens $MAX_TOKENS 

done
